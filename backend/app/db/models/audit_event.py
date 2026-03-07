import uuid
from typing import Optional

from sqlalchemy import String, JSON, Uuid, Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.db.base import Base, IDMixin, TimestampMixin
from backend.app.domain.enums import AggregateType, EventType


class AuditEvent(Base, IDMixin, TimestampMixin):
    __tablename__ = "audit_events"

    aggregate_type: Mapped[AggregateType] = mapped_column(SQLEnum(AggregateType), nullable=False, index=True)
    aggregate_id: Mapped[str] = mapped_column(String, nullable=False, index=True) # cast to string for generic ref
    event_type: Mapped[EventType] = mapped_column(SQLEnum(EventType), nullable=False, index=True)
    actor_identity: Mapped[Optional[str]] = mapped_column(String)
    payload_json: Mapped[Optional[dict]] = mapped_column(JSON, default=dict)

    def __repr__(self) -> str:
        return f"<AuditEvent(id={self.id}, type={self.event_type}, aggregate={self.aggregate_type})>"
