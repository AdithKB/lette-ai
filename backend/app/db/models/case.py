import uuid
from datetime import datetime, timezone
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import ForeignKey, String, JSON, Uuid, DateTime, Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship, foreign

from backend.app.db.base import Base, IDMixin, TimestampMixin
from backend.app.domain.enums import CaseStatus, CaseType, UrgencyLevel

if TYPE_CHECKING:
    from .thread import Thread
    from .actor import Actor
    from .property import Property
    from .assessment import Assessment
    from .recommended_action import RecommendedAction
    from .override import Override
    from .audit_event import AuditEvent


class Case(Base, IDMixin, TimestampMixin):
    __tablename__ = "cases"

    case_type: Mapped[CaseType] = mapped_column(SQLEnum(CaseType), default=CaseType.OTHER, nullable=False)
    status: Mapped[CaseStatus] = mapped_column(SQLEnum(CaseStatus), default=CaseStatus.NEW, nullable=False)
    priority: Mapped[UrgencyLevel] = mapped_column(SQLEnum(UrgencyLevel), default=UrgencyLevel.LOW, nullable=False)
    owner_actor_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, ForeignKey("actors.id"), index=True)
    primary_thread_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, ForeignKey("threads.id"), index=True)
    property_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, ForeignKey("properties.id"), index=True)
    summary_text: Mapped[Optional[str]] = mapped_column(String)
    opened_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    closed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

    # Relationships
    primary_thread: Mapped[Optional["Thread"]] = relationship("Thread", back_populates="cases")
    owner_actor: Mapped[Optional["Actor"]] = relationship("Actor", back_populates="cases")
    property: Mapped[Optional["Property"]] = relationship("Property", back_populates="cases")
    assessments: Mapped[List["Assessment"]] = relationship("Assessment", back_populates="case")
    recommended_actions: Mapped[List["RecommendedAction"]] = relationship("RecommendedAction", back_populates="case")
    overrides: Mapped[List["Override"]] = relationship(
        "Override",
        primaryjoin="and_(Override.target_type=='case', foreign(Override.target_id)==Case.id)",
        viewonly=True,
    )
    audit_events: Mapped[List["AuditEvent"]] = relationship("AuditEvent", primaryjoin="and_(AuditEvent.aggregate_type=='case', cast(Case.id, String)==AuditEvent.aggregate_id)", foreign_keys="AuditEvent.aggregate_id", viewonly=True)

    def __repr__(self) -> str:
        return f"<Case(id={self.id}, type={self.case_type}, status={self.status})>"
