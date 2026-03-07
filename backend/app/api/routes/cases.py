import uuid
from datetime import date, datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import and_, or_, select

from backend.app.api.dependencies import get_db, get_repository
from backend.app.db.models.audit_event import AuditEvent
from backend.app.db.models.document import Document
from backend.app.db.models.override import Override
from backend.app.db.repositories.override import OverrideRepository
from backend.app.db.repositories.case import CaseRepository
from backend.app.schemas.api.case import CaseDetail, AssessmentSummary, RecommendedAction, CaseStatusUpdateRequest
from backend.app.schemas.api.workspace import (
    CaseWorkspaceDetail,
    TimelineEvent,
    TimelineEventCreateRequest,
    TimelineEventCreateResponse,
    TimelineEventEvidence,
    TimelineEventReference,
    TimelineEventSource,
    TimelineEventType,
    WorkspaceActorContext,
    WorkspaceContextPanel,
    WorkspaceDocumentContext,
    WorkspaceHeader,
    WorkspaceLeaseContext,
    WorkspaceRecommendedAction,
    WorkspaceTriageSummary,
)

router = APIRouter(prefix="/v1/cases", tags=["cases"])

@router.get("/{case_id}", response_model=CaseDetail)
def get_case_detail(
    case_id: uuid.UUID,
    cases_repo: CaseRepository = Depends(get_repository(CaseRepository))
):
    case = cases_repo.get_detail(case_id)
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
        
    assessments = []
    actions = []
    
    for assessment in case.assessments:
        assessments.append(AssessmentSummary(
            id=assessment.id,
            urgency=assessment.urgency_level,
            summary=assessment.summary_text or "",
            rationale=assessment.rationale_text or ""
        ))
        for ra in assessment.recommended_actions:
            actions.append(RecommendedAction(
                id=ra.id,
                action_text=ra.action_text,
                suggested_owner=ra.suggested_owner,
                status=ra.status
            ))
            
    return CaseDetail(
        id=case.id,
        status=case.status,
        priority=case.priority,
        summary=case.summary_text,
        thread_ids=[case.primary_thread_id] if case.primary_thread_id else [],
        assessments=assessments,
        actions=actions
    )

@router.patch("/{case_id}/status", response_model=CaseDetail)
def update_case_status(
    case_id: uuid.UUID,
    request: CaseStatusUpdateRequest,
    cases_repo: CaseRepository = Depends(get_repository(CaseRepository))
):
    case = cases_repo.get(case_id)
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
        
    case.status = request.status
    # In a real app we'd log the actor_identity to an audit log
    cases_repo.update(db_obj=case, obj_in={"status": request.status})
    
    return get_case_detail(case_id, cases_repo)


def _event_sort_key(event: TimelineEvent) -> tuple[datetime, str]:
    return event.occurred_at, event.event_id


def _memory_references(memory_payload: object) -> list[str]:
    if not isinstance(memory_payload, dict):
        return []
    refs: list[str] = []
    for key, value in sorted(memory_payload.items(), key=lambda item: str(item[0])):
        refs.append(f"{key}: {value}")
    return refs


def _resolve_event_source(actor_type: object) -> TimelineEventSource:
    actor_type_value = str(actor_type or "").lower()
    if actor_type_value in {"internal", "system"}:
        return TimelineEventSource.INTERNAL
    return TimelineEventSource.CUSTOMER


def _build_evidence_records(assessment) -> list[TimelineEventEvidence]:
    records: list[TimelineEventEvidence] = []
    for evidence in sorted(assessment.evidence, key=lambda row: (row.created_at, str(row.id))):
        message = evidence.message
        if not message:
            continue
        memory_ref = None
        actor = message.sender_actor
        if actor and isinstance(actor.memory_json, dict):
            memory_items = _memory_references(actor.memory_json)
            memory_ref = memory_items[0] if memory_items else None
        records.append(
            TimelineEventEvidence(
                message_id=message.id,
                message_sent_at=message.sent_at,
                snippet_text=evidence.snippet_text,
                memory_reference=memory_ref,
            )
        )
    return records


@router.get("/{case_id}/workspace", response_model=CaseWorkspaceDetail)
def get_case_workspace(
    case_id: uuid.UUID,
    db=Depends(get_db),
    cases_repo: CaseRepository = Depends(get_repository(CaseRepository)),
):
    case = cases_repo.get_workspace_detail(case_id)
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")

    thread = case.primary_thread
    assessments = sorted(case.assessments, key=lambda row: (row.created_at, str(row.id)))
    latest_assessment = assessments[-1] if assessments else None

    message_ids = [message.id for message in (thread.messages if thread else [])]
    assessment_ids = [assessment.id for assessment in assessments]
    action_ids = [action.id for assessment in assessments for action in assessment.recommended_actions]

    override_conditions = [and_(Override.target_type == "case", Override.target_id == case.id)]
    if assessment_ids:
        override_conditions.append(
            and_(Override.target_type == "assessment", Override.target_id.in_(assessment_ids))
        )
    if action_ids:
        override_conditions.append(
            and_(Override.target_type == "recommended_action", Override.target_id.in_(action_ids))
        )
    overrides = list(db.scalars(select(Override).where(or_(*override_conditions))).all())

    audit_conditions = [and_(AuditEvent.aggregate_type == "case", AuditEvent.aggregate_id == str(case.id))]
    if thread:
        audit_conditions.append(
            and_(AuditEvent.aggregate_type == "thread", AuditEvent.aggregate_id == str(thread.id))
        )
    audit_events = list(db.scalars(select(AuditEvent).where(or_(*audit_conditions))).all())

    document_conditions = [and_(Document.entity_type == "case", Document.entity_id == case.id)]
    if thread:
        document_conditions.append(and_(Document.entity_type == "thread", Document.entity_id == thread.id))
    if message_ids:
        document_conditions.append(Document.source_message_id.in_(message_ids))
    documents = list(db.scalars(select(Document).where(or_(*document_conditions))).all())

    property_obj = case.property or (thread.property if thread else None)

    header = WorkspaceHeader(
        case_id=case.id,
        thread_id=thread.id if thread else None,
        status=case.status,
        priority=case.priority,
        summary=case.summary_text or (thread.summary_text if thread else None),
        assigned_to=(case.owner_actor.display_name if case.owner_actor else None),
        review_required=any(assessment.review_required for assessment in assessments),
        opened_at=case.opened_at,
        updated_at=case.updated_at,
    )

    leases: list[WorkspaceLeaseContext] = []
    if property_obj:
        for lease in sorted(property_obj.leases, key=lambda row: (row.start_date or date.min, str(row.id))):
            leases.append(
                WorkspaceLeaseContext(
                    lease_id=lease.id,
                    unit_id=lease.unit_id,
                    unit_label=lease.unit.unit_label if lease.unit else "Unknown Unit",
                    status=lease.status,
                    start_date=lease.start_date,
                    end_date=lease.end_date,
                )
            )

    actor_by_id: dict[uuid.UUID, WorkspaceActorContext] = {}
    for message in (thread.messages if thread else []):
        actor = message.sender_actor
        if not actor:
            continue
        actor_by_id[actor.id] = WorkspaceActorContext(
            actor_id=actor.id,
            display_name=actor.display_name or actor.email or "Unknown",
            actor_type=str(actor.actor_type),
            role_title=actor.role_title,
            organization_name=actor.organization_name,
            memory_references=_memory_references(actor.memory_json),
        )
    if case.owner_actor:
        owner = case.owner_actor
        actor_by_id[owner.id] = WorkspaceActorContext(
            actor_id=owner.id,
            display_name=owner.display_name or owner.email or "Unknown",
            actor_type=str(owner.actor_type),
            role_title=owner.role_title,
            organization_name=owner.organization_name,
            memory_references=_memory_references(owner.memory_json),
        )

    document_context = [
        WorkspaceDocumentContext(
            document_id=document.id,
            file_name=document.file_name,
            ingestion_status=str(document.ingestion_status),
            entity_type=document.entity_type,
            entity_id=document.entity_id,
        )
        for document in sorted(documents, key=lambda row: (row.created_at, str(row.id)))
    ]

    latest_triage = None
    current_recommendations: list[WorkspaceRecommendedAction] = []
    if latest_assessment:
        latest_evidence = _build_evidence_records(latest_assessment)
        latest_triage = WorkspaceTriageSummary(
            assessment_id=latest_assessment.id,
            urgency=latest_assessment.urgency_level,
            summary=latest_assessment.summary_text,
            rationale=latest_assessment.rationale_text,
            review_required=latest_assessment.review_required,
            confidence_score=latest_assessment.confidence_score,
            missing_information=latest_assessment.missing_information_json or [],
            contradictions=latest_assessment.contradictions_json or [],
            risk_tags=latest_assessment.risk_tags_json or [],
        )
        for action in sorted(latest_assessment.recommended_actions, key=lambda row: (row.created_at, str(row.id))):
            current_recommendations.append(
                WorkspaceRecommendedAction(
                    action_id=action.id,
                    assessment_id=latest_assessment.id,
                    action_text=action.action_text,
                    suggested_owner=action.suggested_owner,
                    status=str(action.status),
                    evidence=latest_evidence,
                )
            )

    context = WorkspaceContextPanel(
        property_id=property_obj.id if property_obj else None,
        property_name=property_obj.name if property_obj else None,
        thread_id=thread.id if thread else None,
        thread_external_id=thread.external_thread_id if thread else None,
        leases=leases,
        actors=sorted(actor_by_id.values(), key=lambda row: (row.display_name.lower(), str(row.actor_id))),
        documents=document_context,
        latest_triage=latest_triage,
        current_recommendations=current_recommendations,
    )

    timeline: list[TimelineEvent] = []

    for message in sorted((thread.messages if thread else []), key=lambda row: (row.sent_at, str(row.id))):
        actor = message.sender_actor
        sender_name = actor.display_name if actor and actor.display_name else "Unknown Sender"
        references = []
        if actor:
            references.append(
                TimelineEventReference(
                    reference_type="entity",
                    reference_id=actor.id,
                    label=sender_name,
                )
            )
        for document in sorted(message.documents, key=lambda row: (row.created_at, str(row.id))):
            references.append(
                TimelineEventReference(
                    reference_type="document",
                    reference_id=document.id,
                    label=document.file_name,
                )
            )
        timeline.append(
            TimelineEvent(
                event_id=f"message:{message.id}",
                event_type=TimelineEventType.INBOUND_MESSAGE,
                source=_resolve_event_source(actor.actor_type if actor else None),
                occurred_at=message.sent_at,
                title=message.subject or "Inbound message",
                description=message.body,
                references=references,
                metadata={
                    "thread_position": message.thread_position,
                    "source_label": message.source_label,
                },
            )
        )

    for assessment in assessments:
        evidence = _build_evidence_records(assessment)
        timeline.append(
            TimelineEvent(
                event_id=f"assessment:{assessment.id}",
                event_type=TimelineEventType.TRIAGE_ASSESSMENT,
                source=TimelineEventSource.SYSTEM,
                occurred_at=assessment.created_at,
                title="Triage assessment generated",
                description=assessment.summary_text or "AI triage output recorded",
                references=[
                    TimelineEventReference(
                        reference_type="assessment",
                        reference_id=assessment.id,
                        label="Assessment",
                    )
                ],
                evidence=evidence,
                metadata={
                    "urgency": str(assessment.urgency_level),
                    "review_required": assessment.review_required,
                    "confidence_score": assessment.confidence_score,
                    "missing_information": assessment.missing_information_json or [],
                    "contradictions": assessment.contradictions_json or [],
                    "risk_tags": assessment.risk_tags_json or [],
                },
            )
        )
        for action in sorted(assessment.recommended_actions, key=lambda row: (row.created_at, str(row.id))):
            timeline.append(
                TimelineEvent(
                    event_id=f"recommended_action:{action.id}",
                    event_type=TimelineEventType.RECOMMENDED_ACTION,
                    source=TimelineEventSource.SYSTEM,
                    occurred_at=action.created_at,
                    title="Recommended action",
                    description=action.action_text,
                    references=[
                        TimelineEventReference(
                            reference_type="recommended_action",
                            reference_id=action.id,
                            label="Recommended action",
                        )
                    ],
                    evidence=evidence,
                    metadata={
                        "assessment_id": str(assessment.id),
                        "suggested_owner": action.suggested_owner,
                        "status": str(action.status),
                    },
                )
            )

    for override in sorted(overrides, key=lambda row: (row.created_at, str(row.id))):
        payload = override.override_payload_json or {}
        payload_type = payload.get("event_type")
        if override.target_type == "case" and payload_type == TimelineEventType.INTERNAL_NOTE.value:
            event_type = TimelineEventType.INTERNAL_NOTE
            title = "Internal note"
            description = payload.get("text") or override.reason or ""
        elif override.target_type == "case" and payload_type == TimelineEventType.ACTION_RECORD.value:
            event_type = TimelineEventType.ACTION_RECORD
            title = "Action recorded"
            description = payload.get("text") or override.reason or ""
        else:
            event_type = TimelineEventType.OVERRIDE_MARKER
            title = "Override marker"
            description = override.reason or "Manual override applied"

        timeline.append(
            TimelineEvent(
                event_id=f"override:{override.id}",
                event_type=event_type,
                source=TimelineEventSource.INTERNAL,
                occurred_at=override.created_at,
                title=title,
                description=description,
                references=[
                    TimelineEventReference(
                        reference_type=str(override.target_type),
                        reference_id=override.target_id,
                        label=str(override.target_type),
                    )
                ],
                metadata={
                    "editor_identity": override.editor_identity,
                    "payload": payload,
                },
            )
        )

    for audit_event in sorted(audit_events, key=lambda row: (row.created_at, str(row.id))):
        timeline.append(
            TimelineEvent(
                event_id=f"audit:{audit_event.id}",
                event_type=TimelineEventType.AUDIT_EVENT,
                source=TimelineEventSource.SYSTEM,
                occurred_at=audit_event.created_at,
                title=f"Audit event: {audit_event.event_type}",
                description=(audit_event.payload_json or {}).get("detail", "Audit event recorded"),
                metadata={
                    "aggregate_type": str(audit_event.aggregate_type),
                    "aggregate_id": audit_event.aggregate_id,
                    "actor_identity": audit_event.actor_identity,
                },
            )
        )

    timeline.sort(key=_event_sort_key)
    return CaseWorkspaceDetail(header=header, context=context, timeline=timeline)


@router.post("/{case_id}/timeline-events", response_model=TimelineEventCreateResponse, status_code=201)
def create_workspace_timeline_event(
    case_id: uuid.UUID,
    request: TimelineEventCreateRequest,
    cases_repo: CaseRepository = Depends(get_repository(CaseRepository)),
    override_repo: OverrideRepository = Depends(get_repository(OverrideRepository)),
):
    if request.event_type not in {TimelineEventType.INTERNAL_NOTE, TimelineEventType.ACTION_RECORD}:
        raise HTTPException(
            status_code=400,
            detail="Only internal_note and action_record can be created via this endpoint",
        )

    case = cases_repo.get(case_id)
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")

    payload = {
        "event_type": request.event_type.value,
        "text": request.text,
        **request.metadata,
    }
    override = override_repo.create_override(
        target_type="case",
        target_id=case.id,
        editor_identity=request.actor_identity,
        reason=request.text,
        override_payload=payload,
    )

    return TimelineEventCreateResponse(
        event_id=f"override:{override.id}",
        created_at=override.created_at or datetime.now(timezone.utc),
    )
