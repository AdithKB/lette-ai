import uuid
from typing import Optional, List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.app.api.dependencies import get_repository
from backend.app.db.repositories.case import CaseRepository
from backend.app.schemas.api.queue import QueueList, QueueItem, DashboardSummary
from backend.app.domain.enums import UrgencyLevel

router = APIRouter(prefix="/v1/queue", tags=["queue"])

@router.get("", response_model=QueueList)
def list_queue_items(
    status: Optional[str] = None,
    urgency: Optional[UrgencyLevel] = None,
    property_id: Optional[uuid.UUID] = None,
    review_required: Optional[bool] = None,
    cases_repo: CaseRepository = Depends(get_repository(CaseRepository))
):
    cases = cases_repo.get_queue(
        status=status, 
        urgency=urgency, 
        property_id=property_id,
        review_required=review_required
    )
    
    items = []
    for i, case in enumerate(cases):
        latest_assessment = None
        if case.assessments:
            # Get latest assessment
            latest_assessment = sorted(case.assessments, key=lambda a: a.created_at, reverse=True)[0]
            
        thread = case.primary_thread
        urgency_val = case.priority
        summary_val = case.summary_text or (thread.summary_text if thread else "No summary available")
        
        # Priority reasons (FR-006)
        reasons = []
        if case.priority == UrgencyLevel.CRITICAL:
            reasons.append("Critical Urgency")
        if latest_assessment and latest_assessment.review_required:
            reasons.append("Review Required")
        if latest_assessment and (latest_assessment.confidence_score or 1.0) < 0.7:
            reasons.append("Low Confidence")
            
        # Extract sender info from latest assessment or thread
        sender_name = "Unknown"
        sender_role = "unknown"
        risk_tags = []
        confidence = 1.0
        review_req = False
        
        extracted_dates = []
        extracted_amounts = []
        extracted_entities = []
        urg_rat = ""
        reas = ""
        ev_snip = []
        contra = []
        miss = []
        is_mundane = False
        auto_draft = None
        kb_cites = []
        
        if latest_assessment:
            sender_info = latest_assessment.sender_classification_json or {}
            sender_name = sender_info.get("name", "Unknown")
            sender_role = sender_info.get("role", "unknown")
            risk_tags = latest_assessment.risk_tags_json or []
            confidence = latest_assessment.confidence_score
            review_req = latest_assessment.review_required
            
            structured = latest_assessment.structured_extraction_json or {}
            extracted_dates = structured.get("dates", [])
            extracted_amounts = structured.get("amounts", [])
            extracted_entities = structured.get("entities", [])
            urg_rat = latest_assessment.rationale_text or ""
            reas = latest_assessment.summary_text or ""
            ev_snip = [e.snippet_text for e in latest_assessment.evidence if e.snippet_text]
            contra = latest_assessment.contradictions_json or []
            miss = latest_assessment.missing_information_json or []
            policy = latest_assessment.policy_flags_json or {}
            is_mundane = policy.get("is_mundane", False)
            auto_draft = policy.get("auto_response_draft")
            kb_cites = policy.get("kb_citations", [])
            
            from backend.app.schemas.api.case import RecommendedAction as RASchema
            rec_actions = [
                RASchema(
                    id=ra.id,
                    action_text=ra.action_text,
                    suggested_owner=ra.suggested_owner,
                    status=ra.status
                )
                for ra in latest_assessment.recommended_actions
            ]

        items.append(QueueItem(
            case_id=case.id,
            thread_id=case.primary_thread_id,
            priority_rank=i + 1,
            urgency=urgency_val,
            status=case.status,
            summary=summary_val,
            sender_name=sender_name,
            sender_role=sender_role,
            property_name=case.property.name if case.property else None,
            unit_identifier=thread.external_thread_id if thread else None,
            risk_tags=risk_tags,
            overall_confidence=confidence,
            review_required=review_req,
            opened_at=case.opened_at,
            latest_message_at=thread.latest_message_at if thread else None,
            priority_reasons=reasons,
            
            extracted_dates=extracted_dates,
            extracted_amounts=extracted_amounts,
            extracted_entities=extracted_entities,
            urgency_rationale=urg_rat,
            reasoning=reas,
            evidence_snippets=ev_snip,
            contradictions_detected=contra,
            missing_information=miss,
            is_mundane_question=is_mundane,
            auto_response_draft=auto_draft,
            knowledge_base_citations=kb_cites,
            recommended_actions=rec_actions
        ))
        
    return QueueList(items=items)

@router.get("/dashboard", response_model=DashboardSummary)
def get_dashboard(
    cases_repo: CaseRepository = Depends(get_repository(CaseRepository))
):
    summary = cases_repo.get_dashboard_summary()
    return DashboardSummary(**summary)
