import uuid
from fastapi import APIRouter, Depends, HTTPException
from backend.app.api.dependencies import get_repository
from backend.app.db.repositories.actor import ActorRepository
from backend.app.db.repositories.actor_resolution import (
    ActorResolutionCorrectionRepository,
    ActorResolutionDecisionRepository,
)
from backend.app.db.repositories.entity_workspace import EntityWorkspaceRepository
from backend.app.schemas.api.entities import (
    ActorResolutionCandidateRecord,
    ActorResolutionCorrectionRecord,
    ActorResolutionCorrectionRequest,
    ActorResolutionDetail,
    ActorResolutionEvidenceRecord,
    EntityDetail,
    EntityWorkspaceDetail,
    EntityWorkspaceType,
)

router = APIRouter(prefix="/v1/entities", tags=["entities"])

@router.get("/{entity_id}", response_model=EntityDetail)
def get_entity_detail(
    entity_id: uuid.UUID,
    actor_repo: ActorRepository = Depends(get_repository(ActorRepository))
):
    actor = actor_repo.get(entity_id)
    if not actor:
        raise HTTPException(status_code=404, detail="Entity not found")
        
    return EntityDetail(
        id=actor.id,
        entity_type=actor.actor_type,
        display_name=actor.display_name or actor.email or "Unknown",
        history_summary=f"Role: {actor.role_title}, Org: {actor.organization_name}"
    )


@router.get("/{entity_type}/{entity_id}/workspace", response_model=EntityWorkspaceDetail)
def get_entity_workspace(
    entity_type: EntityWorkspaceType,
    entity_id: uuid.UUID,
    workspace_repo: EntityWorkspaceRepository = Depends(get_repository(EntityWorkspaceRepository)),
):
    workspace = workspace_repo.get_workspace(entity_type=entity_type, entity_id=entity_id)
    if workspace is None:
        raise HTTPException(status_code=404, detail="Entity workspace not found")
    return workspace


@router.get("/resolution/messages/{message_id}", response_model=ActorResolutionDetail)
def get_message_resolution(
    message_id: uuid.UUID,
    decision_repo: ActorResolutionDecisionRepository = Depends(get_repository(ActorResolutionDecisionRepository)),
):
    decision = decision_repo.get_by_message_id(message_id)
    if not decision:
        raise HTTPException(status_code=404, detail="Actor resolution not found for message")

    candidates = sorted(decision.candidates, key=lambda row: row.rank)
    return ActorResolutionDetail(
        id=decision.id,
        message_id=decision.message_id,
        stable_sender_key=decision.stable_sender_key,
        status=decision.status,
        resolution_source=decision.resolution_source,
        resolved_actor_id=decision.resolved_actor_id,
        resolved_actor_type=decision.resolved_actor_type,
        resolved_property_id=decision.resolved_property_id,
        resolved_unit_id=decision.resolved_unit_id,
        resolved_lease_id=decision.resolved_lease_id,
        confidence_score=decision.confidence_score,
        ambiguity_flag=decision.ambiguity_flag,
        requires_review=decision.requires_review,
        evidence=[ActorResolutionEvidenceRecord.model_validate(item) for item in (decision.evidence_json or [])],
        candidates=[
            ActorResolutionCandidateRecord(
                rank=candidate.rank,
                actor_id=candidate.actor_id,
                actor_type=candidate.actor_type,
                property_id=candidate.property_id,
                unit_id=candidate.unit_id,
                lease_id=candidate.lease_id,
                display_name=candidate.display_name,
                organization_name=candidate.organization_name,
                confidence_score=candidate.confidence_score,
                selected=candidate.selected,
                evidence=[ActorResolutionEvidenceRecord.model_validate(item) for item in (candidate.evidence_json or [])],
            )
            for candidate in candidates
        ],
        created_at=decision.created_at,
        updated_at=decision.updated_at,
    )


@router.post("/resolution/corrections", response_model=ActorResolutionCorrectionRecord, status_code=201)
def upsert_resolution_correction(
    request: ActorResolutionCorrectionRequest,
    correction_repo: ActorResolutionCorrectionRepository = Depends(get_repository(ActorResolutionCorrectionRepository)),
):
    rule = correction_repo.upsert_rule(
        stable_sender_key=request.stable_sender_key,
        actor_id=request.actor_id,
        actor_type=request.actor_type,
        property_id=request.property_id,
        unit_id=request.unit_id,
        lease_id=request.lease_id,
        reason=request.reason,
        created_by=request.created_by,
        evidence_json=[
            {
                "kind": "review_correction",
                "detail": request.reason or "Human reviewer correction",
                "score_delta": 1.0,
            }
        ],
    )
    return ActorResolutionCorrectionRecord(
        id=rule.id,
        stable_sender_key=rule.stable_sender_key,
        actor_id=rule.actor_id,
        actor_type=rule.actor_type,
        property_id=rule.property_id,
        unit_id=rule.unit_id,
        lease_id=rule.lease_id,
        reason=rule.reason,
        created_by=rule.created_by,
        active=rule.active,
        created_at=rule.created_at,
        updated_at=rule.updated_at,
    )
