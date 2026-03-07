import uuid
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field

from backend.app.domain.enums import UrgencyLevel
from .case import AssessmentSummary

class MessageRecord(BaseModel):
    id: uuid.UUID
    sent_at: datetime
    sender_display: str
    subject: Optional[str] = None
    body: str

class ThreadDetail(BaseModel):
    id: uuid.UUID
    status: str
    summary: Optional[str] = None
    urgency: UrgencyLevel
    messages: List[MessageRecord]
    assessments: List[AssessmentSummary]
