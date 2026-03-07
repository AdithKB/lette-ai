from typing import Optional, List
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.db.models.message import Message
from backend.app.db.repositories.base import BaseRepository


class MessageRepository(BaseRepository[Message]):
    def __init__(self, db: Session):
        super().__init__(Message, db)

    def get_by_external_id(self, external_id: str) -> Optional[Message]:
        query = select(self.model).where(self.model.external_id == external_id)
        return self.db.scalars(query).first()

    def get_by_thread(self, thread_id: str) -> List[Message]:
        query = select(self.model).where(self.model.thread_id == thread_id).order_by(self.model.sent_at)
        return list(self.db.scalars(query).all())
