from typing import Optional, List
import uuid
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.db.models.unit import Unit
from backend.app.db.repositories.base import BaseRepository


class UnitRepository(BaseRepository[Unit]):
    def __init__(self, db: Session):
        super().__init__(Unit, db)

    def get_by_label_and_property(self, label: str, property_id: uuid.UUID) -> Optional[Unit]:
        query = select(self.model).where(
            self.model.unit_label == label,
            self.model.property_id == property_id
        )
        return self.db.scalars(query).first()

    def get_by_property(self, property_id: uuid.UUID) -> List[Unit]:
        query = select(self.model).where(self.model.property_id == property_id)
        return list(self.db.scalars(query).all())
