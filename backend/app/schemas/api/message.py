import uuid
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field

from backend.app.schemas.shared.common import BaseDomainModel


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
    raw_payload_json: Optional[dict] = Field(default_factory=dict)


class MessageCreate(MessageBase):
    pass


class MessageUpdate(BaseModel):
    read: Optional[bool] = None


class Message(MessageBase, BaseDomainModel):
    pass
