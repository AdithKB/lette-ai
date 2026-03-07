import uuid
from typing import Optional

from sqlalchemy import String, JSON, Uuid, Enum as SQLEnum, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.db.base import Base, IDMixin, TimestampMixin
from backend.app.domain.enums import OverrideTargetType


class Override(Base, IDMixin, TimestampMixin):
    __tablename__ = "overrides"

    target_type: Mapped[OverrideTargetType] = mapped_column(SQLEnum(OverrideTargetType), nullable=False, index=True)
    target_id: Mapped[uuid.UUID] = mapped_column(Uuid, nullable=False, index=True)
    editor_identity: Mapped[str] = mapped_column(String, nullable=False)
    reason: Mapped[Optional[str]] = mapped_column(String)
    override_payload_json: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)

    # Relationships are handled via polymorphic references or backrefs in target models
    # For now we keep it simple with target_type/target_id

    def __repr__(self) -> str:
        return f"<Override(id={self.id}, target_type={self.target_type}, target_id={self.target_id})>"
