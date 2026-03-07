from typing import List, Optional
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload
import uuid

from backend.app.db.models.case import Case
from backend.app.db.models.thread import Thread
from backend.app.db.models.assessment import Assessment
from backend.app.db.repositories.base import BaseRepository
from backend.app.domain.enums import CaseStatus, UrgencyLevel


class CaseRepository(BaseRepository[Case]):
    def __init__(self, db: Session):
        super().__init__(Case, db)

    def get_by_status(self, status: CaseStatus) -> List[Case]:
        query = select(self.model).where(self.model.status == status)
        return list(self.db.scalars(query).all())

    def get_by_property(self, property_id: uuid.UUID) -> List[Case]:
        query = select(self.model).where(self.model.property_id == property_id)
        return list(self.db.scalars(query).all())

    def get_queue(
        self,
        status: Optional[str] = None,
        urgency: Optional[UrgencyLevel] = None,
        property_id: Optional[uuid.UUID] = None
    ) -> List[Case]:
        query = select(self.model).options(
            joinedload(self.model.primary_thread).joinedload(Thread.assessments)
        )
        
        if status:
            query = query.where(self.model.status == status)
        if property_id:
            query = query.where(self.model.property_id == property_id)
        if urgency:
            # Join with primary_thread to filter by urgency
            query = query.join(self.model.primary_thread).where(Thread.urgency_level == urgency)
            
        return list(self.db.scalars(query).unique().all())

    def get_detail(self, case_id: uuid.UUID) -> Optional[Case]:
        query = select(self.model).options(
            joinedload(self.model.primary_thread),
            joinedload(self.model.assessments).joinedload(Assessment.recommended_actions)
        ).where(self.model.id == case_id)
        return self.db.scalars(query).unique().first()
