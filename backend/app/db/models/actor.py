import uuid
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import ForeignKey, String, JSON, Uuid, Float, Boolean, Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.db.base import Base, IDMixin, TimestampMixin
from backend.app.domain.enums import ActorType

if TYPE_CHECKING:
    from .property import Property
    from .unit import Unit
    from .message import Message
    from .lease import Lease
    from .case import Case


class Actor(Base, IDMixin, TimestampMixin):
    __tablename__ = "actors"

    display_name: Mapped[Optional[str]] = mapped_column(String)
    email: Mapped[Optional[str]] = mapped_column(String, index=True)
    actor_type: Mapped[ActorType] = mapped_column(SQLEnum(ActorType), default=ActorType.UNKNOWN, nullable=False)
    organization_name: Mapped[Optional[str]] = mapped_column(String)
    role_title: Mapped[Optional[str]] = mapped_column(String)
    property_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, ForeignKey("properties.id"), index=True)
    unit_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, ForeignKey("units.id"), index=True)
    confidence_score: Mapped[Optional[float]] = mapped_column(Float)
    ambiguity_flag: Mapped[bool] = mapped_column(Boolean, default=False)
    metadata_json: Mapped[Optional[dict]] = mapped_column(JSON, default=dict)
    memory_json: Mapped[Optional[dict]] = mapped_column(JSON, default=dict)

    # Relationships
    property: Mapped[Optional["Property"]] = relationship("Property")
    unit: Mapped[Optional["Unit"]] = relationship("Unit", back_populates="actors")
    messages: Mapped[List["Message"]] = relationship("Message", back_populates="sender_actor")
    cases: Mapped[List["Case"]] = relationship("Case", back_populates="owner_actor")

    def __repr__(self) -> str:
        return f"<Actor(display_name={self.display_name}, type={self.actor_type})>"
