from typing import Optional, List
import uuid
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.db.models.document import Document
from backend.app.db.repositories.base import BaseRepository


class DocumentRepository(BaseRepository[Document]):
    def __init__(self, db: Session):
        super().__init__(Document, db)

    def get_by_message(self, message_id: uuid.UUID) -> List[Document]:
        query = select(self.model).where(self.model.source_message_id == message_id)
        return list(self.db.scalars(query).all())

    def get_by_entity(self, entity_type: str, entity_id: uuid.UUID) -> List[Document]:
        query = select(self.model).where(
            self.model.entity_type == entity_type,
            self.model.entity_id == entity_id
        )
        return list(self.db.scalars(query).all())
