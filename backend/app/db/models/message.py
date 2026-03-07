import uuid
from datetime import datetime, timezone
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import ForeignKey, String, JSON, Uuid, Integer, Boolean, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.db.base import Base, IDMixin, TimestampMixin
from backend.app.domain.enums import IntakeStatus, MessageSourceLabel

if TYPE_CHECKING:
    from .thread import Thread
    from .actor import Actor
    from .property import Property
    from .document import Document
    from .assessment import AssessmentEvidence


class Message(Base, IDMixin, TimestampMixin):
    __tablename__ = "messages"

    external_id: Mapped[Optional[str]] = mapped_column(String, index=True)
    property_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, ForeignKey("properties.id"), index=True)
    thread_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("threads.id"), nullable=False, index=True)
    thread_position: Mapped[Optional[int]] = mapped_column(Integer)
    sent_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    sender_actor_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, ForeignKey("actors.id"), index=True)
    to_recipients_json: Mapped[Optional[list]] = mapped_column(JSON, default=list)
    cc_recipients_json: Mapped[Optional[list]] = mapped_column(JSON, default=list)
    subject: Mapped[Optional[str]] = mapped_column(String)
    body: Mapped[str] = mapped_column(String, nullable=False)
    attachments_json: Mapped[Optional[list]] = mapped_column(JSON, default=list)
    read: Mapped[bool] = mapped_column(Boolean, default=False)
    source_label: Mapped[MessageSourceLabel] = mapped_column(String, default=MessageSourceLabel.MANUAL.value, nullable=False)
    correlation_key: Mapped[Optional[str]] = mapped_column(String, index=True)
    intake_status: Mapped[IntakeStatus] = mapped_column(String, default=IntakeStatus.RECEIVED.value, nullable=False, index=True)
    intake_reasons_json: Mapped[Optional[list]] = mapped_column(JSON, default=list)
    sender_hints_json: Mapped[Optional[dict]] = mapped_column(JSON, default=dict)
    caller_received_at_raw: Mapped[Optional[str]] = mapped_column(String)
    server_received_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    raw_payload_json: Mapped[Optional[dict]] = mapped_column(JSON, default=dict)

    # Relationships
    property: Mapped[Optional["Property"]] = relationship("Property")
    thread: Mapped["Thread"] = relationship("Thread", back_populates="messages")
    sender_actor: Mapped[Optional["Actor"]] = relationship("Actor", back_populates="messages")
    documents: Mapped[List["Document"]] = relationship("Document", back_populates="source_message")
    assessment_evidence: Mapped[List["AssessmentEvidence"]] = relationship("AssessmentEvidence", back_populates="message")

    def __repr__(self) -> str:
        return f"<Message(id={self.id}, subject={self.subject})>"
