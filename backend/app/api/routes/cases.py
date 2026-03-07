import uuid
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.api.dependencies import get_repository
from backend.app.db.repositories.case import CaseRepository
from backend.app.schemas.api.case import CaseDetail, AssessmentSummary, RecommendedAction, CaseStatusUpdateRequest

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
