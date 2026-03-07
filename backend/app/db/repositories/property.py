from typing import Optional
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.db.models.property import Property
from backend.app.db.repositories.base import BaseRepository


class PropertyRepository(BaseRepository[Property]):
    def __init__(self, db: Session):
        super().__init__(Property, db)

    def get_by_external_id(self, external_id: str) -> Optional[Property]:
        query = select(self.model).where(self.model.external_id == external_id)
        return self.db.scalars(query).first()
