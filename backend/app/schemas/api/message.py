import uuid
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field

from backend.app.schemas.shared.common import BaseDomainModel
from backend.app.domain.enums import IntakeStatus, MessageSourceLabel


class MessageBase(BaseModel):
    external_id: Optional[str] = None
    property_id: Optional[uuid.UUID] = None
    thread_id: uuid.UUID
    thread_position: Optional[int] = None
    sent_at: Optional[datetime] = None
    sender_actor_id: Optional[uuid.UUID] = None
    to_recipients_json: List[str] = Field(default_factory=list)
    cc_recipients_json: List[str] = Field(default_factory=list)
    subject: Optional[str] = None
    body: str
    attachments_json: List[dict] = Field(default_factory=list)
    read: bool = False
    source_label: MessageSourceLabel = MessageSourceLabel.MANUAL
    correlation_key: Optional[str] = None
    intake_status: IntakeStatus = IntakeStatus.RECEIVED
    intake_reasons_json: List[str] = Field(default_factory=list)
    sender_hints_json: Optional[dict] = Field(default_factory=dict)
    caller_received_at_raw: Optional[str] = None
    server_received_at: Optional[datetime] = None
    raw_payload_json: Optional[dict] = Field(default_factory=dict)


class MessageCreate(MessageBase):
    pass


class MessageUpdate(BaseModel):
    read: Optional[bool] = None


class Message(MessageBase, BaseDomainModel):
    pass
