import uuid
from datetime import datetime, timezone
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import ForeignKey, String, JSON, Uuid, Integer, Boolean, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.db.base import Base, IDMixin, TimestampMixin

if TYPE_CHECKING:
    from .thread import Thread
    from .actor import Actor
    from .document import Document
    from .assessment import AssessmentEvidence


class Message(Base, IDMixin, TimestampMixin):
    __tablename__ = "messages"

    external_id: Mapped[Optional[str]] = mapped_column(String, index=True)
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
    raw_payload_json: Mapped[Optional[dict]] = mapped_column(JSON, default=dict)

    # Relationships
    thread: Mapped["Thread"] = relationship("Thread", back_populates="messages")
    sender_actor: Mapped[Optional["Actor"]] = relationship("Actor", back_populates="messages")
    documents: Mapped[List["Document"]] = relationship("Document", back_populates="source_message")
    assessment_evidence: Mapped[List["AssessmentEvidence"]] = relationship("AssessmentEvidence", back_populates="message")

    def __repr__(self) -> str:
        return f"<Message(id={self.id}, subject={self.subject})>"
