import uuid
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import ForeignKey, String, JSON, Uuid, Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship, foreign

from backend.app.db.base import Base, IDMixin, TimestampMixin
from backend.app.domain.enums import UrgencyLevel, EvidenceKind

if TYPE_CHECKING:
    from .thread import Thread
    from .case import Case
    from .message import Message
    from .recommended_action import RecommendedAction
    from .override import Override


class Assessment(Base, IDMixin, TimestampMixin):
    __tablename__ = "assessments"

    thread_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("threads.id"), nullable=False, index=True)
    case_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, ForeignKey("cases.id"), index=True)
    workflow_run_id: Mapped[Optional[str]] = mapped_column(String)
    topic: Mapped[Optional[str]] = mapped_column(String)
    intent: Mapped[Optional[str]] = mapped_column(String)
    sender_classification_json: Mapped[Optional[dict]] = mapped_column(JSON, default=dict)
    structured_extraction_json: Mapped[Optional[dict]] = mapped_column(JSON, default=dict)
    urgency_level: Mapped[UrgencyLevel] = mapped_column(SQLEnum(UrgencyLevel), default=UrgencyLevel.LOW, nullable=False)
    risk_tags_json: Mapped[Optional[list]] = mapped_column(JSON, default=list)
    summary_text: Mapped[Optional[str]] = mapped_column(String)
    rationale_text: Mapped[Optional[str]] = mapped_column(String)
    missing_information_json: Mapped[Optional[list]] = mapped_column(JSON, default=list)
    contradictions_json: Mapped[Optional[list]] = mapped_column(JSON, default=list)
    policy_flags_json: Mapped[Optional[dict]] = mapped_column(JSON, default=dict)
    confidence_score: Mapped[float] = mapped_column(default=1.0)
    review_required: Mapped[bool] = mapped_column(default=False)

    # Relationships
    thread: Mapped["Thread"] = relationship("Thread", back_populates="assessments")
    case: Mapped[Optional["Case"]] = relationship("Case", back_populates="assessments")
    recommended_actions: Mapped[List["RecommendedAction"]] = relationship("RecommendedAction", back_populates="assessment")
    evidence: Mapped[List["AssessmentEvidence"]] = relationship("AssessmentEvidence", back_populates="assessment")
    overrides: Mapped[List["Override"]] = relationship(
        "Override",
        primaryjoin="and_(Override.target_type=='assessment', foreign(Override.target_id)==Assessment.id)",
        viewonly=True,
    )

    def __repr__(self) -> str:
        return f"<Assessment(id={self.id}, urgency={self.urgency_level})>"


class AssessmentEvidence(Base, IDMixin, TimestampMixin):
    __tablename__ = "assessment_evidence"

    assessment_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("assessments.id"), nullable=False, index=True)
    message_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("messages.id"), nullable=False, index=True)
    evidence_kind: Mapped[EvidenceKind] = mapped_column(SQLEnum(EvidenceKind), default=EvidenceKind.TEXT_SNIPPET, nullable=False)
    snippet_text: Mapped[Optional[str]] = mapped_column(String)

    # Relationships
    assessment: Mapped["Assessment"] = relationship("Assessment", back_populates="evidence")
    message: Mapped["Message"] = relationship("Message", back_populates="assessment_evidence")

    def __repr__(self) -> str:
        return f"<AssessmentEvidence(assessment_id={self.assessment_id}, message_id={self.message_id})>"
