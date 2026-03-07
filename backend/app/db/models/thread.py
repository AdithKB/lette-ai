import uuid
from datetime import datetime, timezone
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import String, JSON, DateTime, Enum as SQLEnum, ForeignKey, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.db.base import Base, IDMixin, TimestampMixin
from backend.app.domain.enums import UrgencyLevel

if TYPE_CHECKING:
    from .message import Message
    from .case import Case
    from .assessment import Assessment
    from .audit_event import AuditEvent


class Thread(Base, IDMixin, TimestampMixin):
    __tablename__ = "threads"

    external_thread_id: Mapped[Optional[str]] = mapped_column(String, index=True)
    property_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, ForeignKey("properties.id"), index=True)
    current_status: Mapped[str] = mapped_column(String, default="active")
    summary_text: Mapped[Optional[str]] = mapped_column(String)
    latest_message_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    urgency_level: Mapped[UrgencyLevel] = mapped_column(SQLEnum(UrgencyLevel), default=UrgencyLevel.LOW, nullable=False)
    risk_tags_json: Mapped[Optional[list]] = mapped_column(JSON, default=list)
    unresolved_items_json: Mapped[Optional[list]] = mapped_column(JSON, default=list)

    # Relationships
    property: Mapped[Optional["Property"]] = relationship("Property")
    messages: Mapped[List["Message"]] = relationship("Message", back_populates="thread", cascade="all, delete-orphan")
    cases: Mapped[List["Case"]] = relationship("Case", back_populates="primary_thread")
    assessments: Mapped[List["Assessment"]] = relationship("Assessment", back_populates="thread")
    audit_events: Mapped[List["AuditEvent"]] = relationship("AuditEvent", primaryjoin="and_(AuditEvent.aggregate_type=='thread', cast(Thread.id, String)==AuditEvent.aggregate_id)", foreign_keys="AuditEvent.aggregate_id", viewonly=True)

    def __repr__(self) -> str:
        return f"<Thread(id={self.id}, external_id={self.external_thread_id})>"
