import uuid
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field

from backend.app.domain.enums import UrgencyLevel
from .case import AssessmentSummary

class MessageRecord(BaseModel):
    id: uuid.UUID
    property_id: Optional[uuid.UUID] = None
    sent_at: datetime
    sender_display: str
    subject: Optional[str] = None
    body: str
    source_label: Optional[str] = None
    direction: str = "inbound"
    to_recipients: List[str] = Field(default_factory=list)
    cc_recipients: List[str] = Field(default_factory=list)

class ThreadDetail(BaseModel):
    id: uuid.UUID
    property_id: Optional[uuid.UUID] = None
    status: str
    summary: Optional[str] = None
    urgency: UrgencyLevel
    messages: List[MessageRecord]
    assessments: List[AssessmentSummary]
