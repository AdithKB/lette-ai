from typing import Optional, List
import uuid
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend.app.db.models.actor import Actor
from backend.app.db.repositories.base import BaseRepository


class ActorRepository(BaseRepository[Actor]):
    def __init__(self, db: Session):
        super().__init__(Actor, db)

    def get_by_email(self, email: str, property_id: Optional[uuid.UUID] = None) -> Optional[Actor]:
        query = select(self.model).where(self.model.email == email)
        if property_id:
            query = query.where(self.model.property_id == property_id)
        return self.db.scalars(query).first()

    def get_by_property(self, property_id: uuid.UUID) -> List[Actor]:
        query = select(self.model).where(self.model.property_id == property_id)
        return list(self.db.scalars(query).all())

    def list_by_email(self, email: str) -> List[Actor]:
        query = select(self.model).where(func.lower(self.model.email) == email.lower())
        return list(self.db.scalars(query).all())

    def list_by_display_name(self, display_name: str, property_id: Optional[uuid.UUID] = None) -> List[Actor]:
        query = select(self.model).where(func.lower(self.model.display_name) == display_name.lower())
        if property_id is not None:
            query = query.where(self.model.property_id == property_id)
        return list(self.db.scalars(query).all())
