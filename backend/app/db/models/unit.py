import uuid
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import ForeignKey, String, JSON, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.db.base import Base, IDMixin, TimestampMixin

if TYPE_CHECKING:
    from .property import Property
    from .lease import Lease
    from .actor import Actor


class Unit(Base, IDMixin, TimestampMixin):
    __tablename__ = "units"

    property_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("properties.id"), nullable=False, index=True)
    unit_label: Mapped[str] = mapped_column(String, nullable=False)
    metadata_json: Mapped[Optional[dict]] = mapped_column(JSON, default=dict)

    # Relationships
    property: Mapped["Property"] = relationship("Property", back_populates="units")
    leases: Mapped[List["Lease"]] = relationship("Lease", back_populates="unit")
    actors: Mapped[List["Actor"]] = relationship("Actor", back_populates="unit")

    def __repr__(self) -> str:
        return f"<Unit(label={self.unit_label})>"
