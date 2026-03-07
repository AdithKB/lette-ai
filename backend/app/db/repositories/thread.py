from typing import Optional
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.db.models.thread import Thread
from backend.app.db.repositories.base import BaseRepository


class ThreadRepository(BaseRepository[Thread]):
    def __init__(self, db: Session):
        super().__init__(Thread, db)

    def get_by_external_id(self, external_thread_id: str) -> Optional[Thread]:
        query = select(self.model).where(self.model.external_thread_id == external_thread_id)
        return self.db.scalars(query).first()
