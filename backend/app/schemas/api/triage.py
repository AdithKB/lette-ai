from pydantic import BaseModel, Field
from typing import Optional

from backend.app.domain.enums import UrgencyLevel
from backend.app.schemas.workflow.multi_agent import DispatchRecord, OutreachDraft

class TriageExecutionResponse(BaseModel):
    workflow_run_id: str
    status: str
    trace_id: Optional[str] = None


class MultiAgentOutreachRequest(BaseModel):
    auto_send: bool = False
    max_recipients: int = Field(default=3, ge=1, le=20)
    user_request: Optional[str] = None
    selected_recipients: list[str] = Field(default_factory=list)


class MultiAgentOutreachResponse(BaseModel):
    workflow_run_id: str
    status: str
    urgency: Optional[UrgencyLevel] = None
    sift_summary: Optional[str] = None
    drafts: list[OutreachDraft] = Field(default_factory=list)
    sent_messages: list[DispatchRecord] = Field(default_factory=list)
    errors: list[str] = Field(default_factory=list)
