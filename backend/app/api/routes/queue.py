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
        
        if latest_assessment:
            sender_info = latest_assessment.sender_classification_json or {}
            sender_name = sender_info.get("name", "Unknown")
            sender_role = sender_info.get("role", "unknown")
            risk_tags = latest_assessment.risk_tags_json or []
            confidence = latest_assessment.confidence_score
            review_req = latest_assessment.review_required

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
            unit_identifier=thread.external_thread_id if thread else None, # Unit identifier might be in thread metadata
            risk_tags=risk_tags,
            overall_confidence=confidence,
            review_required=review_req,
            opened_at=case.opened_at,
            latest_message_at=thread.latest_message_at if thread else None,
            priority_reasons=reasons
        ))
        
    return QueueList(items=items)

@router.get("/dashboard", response_model=DashboardSummary)
def get_dashboard(
    cases_repo: CaseRepository = Depends(get_repository(CaseRepository))
):
    summary = cases_repo.get_dashboard_summary()
    return DashboardSummary(**summary)
