from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import String, Integer, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.db.base import Base, IDMixin, TimestampMixin

if TYPE_CHECKING:
    from .unit import Unit
    from .lease import Lease
    from .message import Message
    from .case import Case


class Property(Base, IDMixin, TimestampMixin):
    __tablename__ = "properties"

    external_id: Mapped[Optional[str]] = mapped_column(String, index=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    property_type: Mapped[Optional[str]] = mapped_column(String)
    manager_name: Mapped[Optional[str]] = mapped_column(String)
    unit_count: Mapped[Optional[int]] = mapped_column(Integer)
    metadata_json: Mapped[Optional[dict]] = mapped_column(JSON, default=dict)

    # Relationships
    units: Mapped[List["Unit"]] = relationship("Unit", back_populates="property", cascade="all, delete-orphan")
    leases: Mapped[List["Lease"]] = relationship("Lease", back_populates="property")
    cases: Mapped[List["Case"]] = relationship("Case", back_populates="property")

    def __repr__(self) -> str:
        return f"<Property(name={self.name})>"
