import uuid
from typing import Optional

from sqlalchemy import ForeignKey, JSON, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.db.base import Base, IDMixin, TimestampMixin
from backend.app.domain.enums import IntakeStatus, MessageSourceLabel


class IntakeEvent(Base, IDMixin, TimestampMixin):
    __tablename__ = "intake_events"

    status: Mapped[IntakeStatus] = mapped_column(String, nullable=False, index=True)
    source_label: Mapped[MessageSourceLabel] = mapped_column(String, nullable=False, index=True)
    reason_code: Mapped[Optional[str]] = mapped_column(String)
    reason_detail: Mapped[Optional[str]] = mapped_column(String)
    correlation_key: Mapped[Optional[str]] = mapped_column(String, index=True)
    canonical_message_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, ForeignKey("messages.id"), index=True)
    duplicate_of_message_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, ForeignKey("messages.id"), index=True)
    raw_payload_json: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    normalized_payload_json: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)

    def __repr__(self) -> str:
        return f"<IntakeEvent(id={self.id}, status={self.status})>"
