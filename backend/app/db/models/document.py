import uuid
from typing import TYPE_CHECKING, Optional

from sqlalchemy import ForeignKey, String, Uuid, Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.db.base import Base, IDMixin, TimestampMixin
from backend.app.domain.enums import IngestionStatus

if TYPE_CHECKING:
    from .message import Message


class Document(Base, IDMixin, TimestampMixin):
    __tablename__ = "documents"

    entity_type: Mapped[str] = mapped_column(String, nullable=False)
    entity_id: Mapped[uuid.UUID] = mapped_column(Uuid, nullable=False, index=True)
    source_message_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, ForeignKey("messages.id"), index=True)
    file_name: Mapped[str] = mapped_column(String, nullable=False)
    mime_type: Mapped[Optional[str]] = mapped_column(String)
    storage_path: Mapped[str] = mapped_column(String, nullable=False)
    extracted_text: Mapped[Optional[str]] = mapped_column(String)
    ingestion_status: Mapped[IngestionStatus] = mapped_column(SQLEnum(IngestionStatus), default=IngestionStatus.PENDING, nullable=False)

    # Relationships
    source_message: Mapped[Optional["Message"]] = relationship("Message", back_populates="documents")

    def __repr__(self) -> str:
        return f"<Document(file_name={self.file_name}, status={self.ingestion_status})>"
