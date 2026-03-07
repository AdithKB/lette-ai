import uuid
from typing import Optional, List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.app.api.dependencies import get_repository
from backend.app.db.repositories.case import CaseRepository
from backend.app.schemas.api.queue import QueueList, QueueItem
from backend.app.domain.enums import UrgencyLevel

router = APIRouter(prefix="/v1/queue", tags=["queue"])

@router.get("", response_model=QueueList)
def list_queue_items(
    status: Optional[str] = None,
    urgency: Optional[UrgencyLevel] = None,
    property_id: Optional[uuid.UUID] = None,
    cases_repo: CaseRepository = Depends(get_repository(CaseRepository))
):
    cases = cases_repo.get_queue(status=status, urgency=urgency, property_id=property_id)
    
    items = []
    for i, case in enumerate(cases):
        thread = case.primary_thread
        urgency_val = thread.urgency_level if thread else UrgencyLevel.LOW
        summary_val = thread.summary_text if thread else "No summary available"
        
        items.append(QueueItem(
            case_id=case.id,
            thread_id=case.primary_thread_id,
            priority_rank=i + 1,
            urgency=urgency_val,
            status=case.status,
            summary=summary_val
        ))
        
    return QueueList(items=items)
