import uuid
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import ForeignKey, String, Uuid, Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship, foreign

from backend.app.db.base import Base, IDMixin, TimestampMixin
from backend.app.domain.enums import ActionStatus

if TYPE_CHECKING:
    from .assessment import Assessment
    from .case import Case
    from .override import Override


class RecommendedAction(Base, IDMixin, TimestampMixin):
    __tablename__ = "recommended_actions"

    assessment_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("assessments.id"), nullable=False, index=True)
    case_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, ForeignKey("cases.id"), index=True)
    action_text: Mapped[str] = mapped_column(String, nullable=False)
    suggested_owner: Mapped[Optional[str]] = mapped_column(String)
    target_response_window: Mapped[Optional[str]] = mapped_column(String)
    status: Mapped[ActionStatus] = mapped_column(SQLEnum(ActionStatus), default=ActionStatus.PROPOSED, nullable=False)

    # Relationships
    assessment: Mapped["Assessment"] = relationship("Assessment", back_populates="recommended_actions")
    case: Mapped[Optional["Case"]] = relationship("Case", back_populates="recommended_actions")
    overrides: Mapped[List["Override"]] = relationship(
        "Override",
        primaryjoin="and_(Override.target_type=='recommended_action', foreign(Override.target_id)==RecommendedAction.id)",
        viewonly=True,
    )

    def __repr__(self) -> str:
        return f"<RecommendedAction(id={self.id}, status={self.status})>"
