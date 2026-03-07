import uuid
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import Boolean, Float, ForeignKey, Integer, JSON, String, Uuid, Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.db.base import Base, IDMixin, TimestampMixin
from backend.app.domain.enums import ActorResolutionSource, ActorResolutionStatus, ActorType

if TYPE_CHECKING:
    from .actor import Actor
    from .lease import Lease
    from .message import Message
    from .property import Property
    from .unit import Unit


class ActorResolutionDecision(Base, IDMixin, TimestampMixin):
    __tablename__ = "actor_resolution_decisions"

    message_id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        ForeignKey("messages.id"),
        nullable=False,
        unique=True,
        index=True,
    )
    stable_sender_key: Mapped[Optional[str]] = mapped_column(String, index=True)
    status: Mapped[ActorResolutionStatus] = mapped_column(
        SQLEnum(ActorResolutionStatus),
        nullable=False,
        default=ActorResolutionStatus.UNKNOWN,
    )
    resolution_source: Mapped[ActorResolutionSource] = mapped_column(
        SQLEnum(ActorResolutionSource),
        nullable=False,
        default=ActorResolutionSource.AUTOMATED,
    )
    resolved_actor_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, ForeignKey("actors.id"), index=True)
    resolved_actor_type: Mapped[ActorType] = mapped_column(
        SQLEnum(ActorType),
        nullable=False,
        default=ActorType.UNKNOWN,
    )
    resolved_property_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, ForeignKey("properties.id"), index=True)
    resolved_unit_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, ForeignKey("units.id"), index=True)
    resolved_lease_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, ForeignKey("leases.id"), index=True)
    confidence_score: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    ambiguity_flag: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    requires_review: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    evidence_json: Mapped[list] = mapped_column(JSON, nullable=False, default=list)

    message: Mapped["Message"] = relationship("Message")
    resolved_actor: Mapped[Optional["Actor"]] = relationship("Actor")
    resolved_property: Mapped[Optional["Property"]] = relationship("Property")
    resolved_unit: Mapped[Optional["Unit"]] = relationship("Unit")
    resolved_lease: Mapped[Optional["Lease"]] = relationship("Lease")
    candidates: Mapped[List["ActorResolutionCandidate"]] = relationship(
        "ActorResolutionCandidate",
        back_populates="decision",
        cascade="all, delete-orphan",
    )


class ActorResolutionCandidate(Base, IDMixin, TimestampMixin):
    __tablename__ = "actor_resolution_candidates"

    decision_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("actor_resolution_decisions.id"), nullable=False, index=True)
    rank: Mapped[int] = mapped_column(Integer, nullable=False)
    actor_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, ForeignKey("actors.id"), index=True)
    actor_type: Mapped[ActorType] = mapped_column(SQLEnum(ActorType), nullable=False, default=ActorType.UNKNOWN)
    property_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, ForeignKey("properties.id"), index=True)
    unit_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, ForeignKey("units.id"), index=True)
    lease_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, ForeignKey("leases.id"), index=True)
    display_name: Mapped[Optional[str]] = mapped_column(String)
    organization_name: Mapped[Optional[str]] = mapped_column(String)
    confidence_score: Mapped[float] = mapped_column(Float, nullable=False)
    selected: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    evidence_json: Mapped[list] = mapped_column(JSON, nullable=False, default=list)

    decision: Mapped["ActorResolutionDecision"] = relationship("ActorResolutionDecision", back_populates="candidates")
    actor: Mapped[Optional["Actor"]] = relationship("Actor")
    property: Mapped[Optional["Property"]] = relationship("Property")
    unit: Mapped[Optional["Unit"]] = relationship("Unit")
    lease: Mapped[Optional["Lease"]] = relationship("Lease")


class ActorResolutionCorrectionRule(Base, IDMixin, TimestampMixin):
    __tablename__ = "actor_resolution_correction_rules"

    stable_sender_key: Mapped[str] = mapped_column(String, nullable=False, unique=True, index=True)
    actor_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, ForeignKey("actors.id"), index=True)
    actor_type: Mapped[ActorType] = mapped_column(SQLEnum(ActorType), nullable=False, default=ActorType.UNKNOWN)
    property_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, ForeignKey("properties.id"), index=True)
    unit_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, ForeignKey("units.id"), index=True)
    lease_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, ForeignKey("leases.id"), index=True)
    reason: Mapped[Optional[str]] = mapped_column(String)
    created_by: Mapped[str] = mapped_column(String, nullable=False)
    active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    evidence_json: Mapped[list] = mapped_column(JSON, nullable=False, default=list)

    actor: Mapped[Optional["Actor"]] = relationship("Actor")
    property: Mapped[Optional["Property"]] = relationship("Property")
    unit: Mapped[Optional["Unit"]] = relationship("Unit")
    lease: Mapped[Optional["Lease"]] = relationship("Lease")
