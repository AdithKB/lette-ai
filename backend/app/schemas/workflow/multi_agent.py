from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, Field

from backend.app.domain.enums import UrgencyLevel


class DataSifterFinding(BaseModel):
    target_type: str
    actor_id: Optional[UUID] = None
    recipient: str
    rationale: str
    confidence: float = Field(ge=0.0, le=1.0)


class DataSifterOutput(BaseModel):
    summary: str
    urgency: UrgencyLevel
    needs_outreach: bool
    findings: List[DataSifterFinding] = Field(default_factory=list)


class OutreachDraft(BaseModel):
    target_type: str
    recipient: str
    subject: str
    body: str
    channel: str = "email"
    send_now: bool = False


class OutreachAgentOutput(BaseModel):
    manager_note: str
    drafts: List[OutreachDraft] = Field(default_factory=list)


class DispatchRecord(BaseModel):
    recipient: str
    channel: str
    status: str
    sent_at: datetime
    message_id: Optional[UUID] = None
    subject: Optional[str] = None
