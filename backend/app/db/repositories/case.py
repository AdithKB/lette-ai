from typing import List
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.db.models.case import Case
from backend.app.db.repositories.base import BaseRepository
from backend.app.domain.enums import CaseStatus


class CaseRepository(BaseRepository[Case]):
    def __init__(self, db: Session):
        super().__init__(Case, db)

    def get_by_status(self, status: CaseStatus) -> List[Case]:
        query = select(self.model).where(self.model.status == status)
        return list(self.db.scalars(query).all())

    def get_by_property(self, property_id: str) -> List[Case]:
        query = select(self.model).where(self.model.property_id == property_id)
        return list(self.db.scalars(query).all())
