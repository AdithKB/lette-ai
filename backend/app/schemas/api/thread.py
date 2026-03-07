from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field

from backend.app.domain.enums import UrgencyLevel
from backend.app.schemas.shared.common import BaseDomainModel


class ThreadBase(BaseModel):
    external_thread_id: Optional[str] = None
    current_status: str = "active"
    summary_text: Optional[str] = None
    latest_message_at: Optional[datetime] = None
    urgency_level: UrgencyLevel = UrgencyLevel.LOW
    risk_tags_json: List[str] = Field(default_factory=list)
    unresolved_items_json: List[str] = Field(default_factory=list)


class ThreadCreate(ThreadBase):
    pass


class ThreadUpdate(BaseModel):
    current_status: Optional[str] = None
    summary_text: Optional[str] = None
    latest_message_at: Optional[datetime] = None
    urgency_level: Optional[UrgencyLevel] = None
    risk_tags_json: Optional[List[str]] = None
    unresolved_items_json: Optional[List[str]] = None


class Thread(ThreadBase, BaseDomainModel):
    pass
