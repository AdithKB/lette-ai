from datetime import datetime
from typing import Any, Optional
from uuid import UUID

from pydantic import BaseModel, Field, field_validator

from backend.app.domain.enums import IntakeStatus, MessageSourceLabel


class DatasetImportRequest(BaseModel):
    source_path: str


class DatasetImportResponse(BaseModel):
    import_id: str
    status: str


class SenderHints(BaseModel):
    display_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    external_actor_ref: Optional[str] = None


class TranscriptFragment(BaseModel):
    speaker_label: Optional[str] = None
    text: str = Field(min_length=1)


class InboundAttachment(BaseModel):
    file_name: Optional[str] = None
    mime_type: Optional[str] = None
    storage_path: Optional[str] = None
    external_url: Optional[str] = None
    content_base64: Optional[str] = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class InboundMessageRequest(BaseModel):
    source_label: MessageSourceLabel
    correlation_key: Optional[str] = Field(default=None, max_length=255)
    upstream_message_id: Optional[str] = None
    upstream_thread_id: Optional[str] = None
    caller_received_at: Optional[datetime] = None
    caller_received_at_raw: Optional[str] = None

    subject: Optional[str] = None
    body: Optional[str] = None
    transcript_text: Optional[str] = None
    transcript_fragments: list[TranscriptFragment] = Field(default_factory=list)

    sender_hints: SenderHints = Field(default_factory=SenderHints)
    to_recipients: list[str] = Field(default_factory=list)
    cc_recipients: list[str] = Field(default_factory=list)

    property_external_id_hint: Optional[str] = None
    attachments: list[InboundAttachment] = Field(default_factory=list)
    force_quarantine: bool = False

    @field_validator("body", "transcript_text")
    @classmethod
    def normalize_optional_text(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        stripped = value.strip()
        return stripped if stripped else None

class InboundMessageIntakeResponse(BaseModel):
    intake_event_id: UUID
    intake_status: IntakeStatus
    canonical_message_id: Optional[UUID] = None
    duplicate_of_message_id: Optional[UUID] = None
    thread_id: Optional[UUID] = None
    reason_code: Optional[str] = None
    reason_detail: Optional[str] = None
