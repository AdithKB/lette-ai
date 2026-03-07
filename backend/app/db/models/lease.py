import uuid
from datetime import date
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import ForeignKey, String, JSON, Uuid, Date
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.db.base import Base, IDMixin, TimestampMixin

if TYPE_CHECKING:
    from .property import Property
    from .unit import Unit


class Lease(Base, IDMixin, TimestampMixin):
    __tablename__ = "leases"

    property_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("properties.id"), nullable=False, index=True)
    unit_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("units.id"), nullable=False, index=True)
    status: Mapped[str] = mapped_column(String, default="active")
    start_date: Mapped[Optional[date]] = mapped_column(Date)
    end_date: Mapped[Optional[date]] = mapped_column(Date)
    terms_json: Mapped[Optional[dict]] = mapped_column(JSON, default=dict)
    metadata_json: Mapped[Optional[dict]] = mapped_column(JSON, default=dict)

    # Relationships
    property: Mapped["Property"] = relationship("Property", back_populates="leases")
    unit: Mapped["Unit"] = relationship("Unit", back_populates="leases")

    def __repr__(self) -> str:
        return f"<Lease(property_id={self.property_id}, unit_id={self.unit_id})>"
