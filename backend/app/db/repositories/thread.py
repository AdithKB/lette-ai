from typing import Optional, List
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload
import uuid

from backend.app.db.models.thread import Thread
from backend.app.db.models.message import Message
from backend.app.db.repositories.base import BaseRepository


class ThreadRepository(BaseRepository[Thread]):
    def __init__(self, db: Session):
        super().__init__(Thread, db)

    def get_by_external_id(self, external_thread_id: str) -> Optional[Thread]:
        query = select(self.model).where(self.model.external_thread_id == external_thread_id)
        return self.db.scalars(query).first()

    def get_with_messages(self, thread_id: uuid.UUID) -> Optional[Thread]:
        query = select(self.model).options(joinedload(self.model.messages)).where(self.model.id == thread_id)
        return self.db.scalars(query).unique().first()

    def get_detail(self, thread_id: uuid.UUID) -> Optional[Thread]:
        query = select(self.model).options(
            joinedload(self.model.messages).joinedload(Message.sender_actor),
            joinedload(self.model.assessments)
        ).where(self.model.id == thread_id)
        return self.db.scalars(query).unique().first()
