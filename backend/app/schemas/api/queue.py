from pydantic import BaseModel
from typing import List
from uuid import UUID
from backend.app.domain.enums import UrgencyLevel

class QueueItem(BaseModel):
    case_id: UUID
    thread_id: UUID
    priority_rank: int
    urgency: UrgencyLevel
    status: str
    summary: str

class QueueList(BaseModel):
    items: List[QueueItem]
