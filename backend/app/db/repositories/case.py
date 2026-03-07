from typing import List, Optional
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload
import uuid

from backend.app.db.models.case import Case
from backend.app.db.models.thread import Thread
from backend.app.db.models.assessment import Assessment, AssessmentEvidence
from backend.app.db.models.actor import Actor
from backend.app.db.models.lease import Lease
from backend.app.db.models.message import Message
from backend.app.db.models.property import Property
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
        property_id: Optional[uuid.UUID] = None,
        review_required: Optional[bool] = None,
        sort_by: Optional[str] = "priority"
    ) -> List[Case]:
        # Use Case as base query
        query = select(self.model).options(
            joinedload(self.model.primary_thread).joinedload(Thread.assessments),
            joinedload(self.model.property),
            joinedload(self.model.assessments).joinedload(Assessment.recommended_actions),
            joinedload(self.model.assessments).joinedload(Assessment.evidence)
        )
        
        # Apply filters
        if status:
            query = query.where(self.model.status == status)
        if property_id:
            query = query.where(self.model.property_id == property_id)
        if urgency:
            query = query.where(self.model.priority == urgency)
        if review_required is not None:
            # Check if any assessment for the case requires review
            query = query.join(self.model.assessments).where(Assessment.review_required == review_required)

        # Basic results first - we'll do the complex sorting in memory for now
        # because SQLAlchemy expressions for our complex rules would be very verbose.
        # In a real app we'd likely use a dedicated view or more complex SQL.
        cases = list(self.db.scalars(query).unique().all())
        
        # Sort logic: 
        # 1. Critical Urgency
        # 2. Review Required
        # 3. Aging (opened_at)
        # 4. Risk Tags count
        
        urgency_map = {
            UrgencyLevel.CRITICAL: 0,
            UrgencyLevel.HIGH: 1,
            UrgencyLevel.MEDIUM: 2,
            UrgencyLevel.LOW: 3
        }
        
        def sort_key(c: Case):
            # Items needing review float higher within their urgency bucket
            needs_review = any(a.review_required for a in c.assessments)
            
            # Aging (lower value = older = higher priority)
            age_factor = c.opened_at.timestamp() if c.opened_at else 0
            
            return (
                urgency_map.get(c.priority, 3),
                0 if needs_review else 1,
                age_factor
            )
            
        cases.sort(key=sort_key)
        return cases

    def get_dashboard_summary(self) -> dict:
        from datetime import datetime, timezone, timedelta
        
        # Total open cases
        open_cases_query = select(self.model).where(self.model.status != CaseStatus.RESOLVED)
        open_cases = list(self.db.scalars(open_cases_query).all())
        
        total_open = len(open_cases)
        critical = len([c for c in open_cases if c.priority == UrgencyLevel.CRITICAL])
        review_backlog = len([c for c in open_cases if any(a.review_required for a in c.assessments)])
        
        # Aging: older than 24h
        cutoff = datetime.now(timezone.utc) - timedelta(hours=24)
        aging = len([c for c in open_cases if c.opened_at < cutoff])
        
        # Property distribution
        property_counts = {}
        for c in open_cases:
            p_name = c.property.name if c.property else "Unknown"
            property_counts[p_name] = property_counts.get(p_name, 0) + 1
            
        # Risk distribution (flattened across assessments)
        risk_dist = {}
        for c in open_cases:
            for a in c.assessments:
                for tag in (a.risk_tags_json or []):
                    risk_dist[tag] = risk_dist.get(tag, 0) + 1
                    
        return {
            "total_open_cases": total_open,
            "critical_cases": critical,
            "review_backlog": review_backlog,
            "aging_backlog": aging,
            "workload_by_property": property_counts,
            "risk_distribution": risk_dist
        }

    def get_detail(self, case_id: uuid.UUID) -> Optional[Case]:
        query = select(self.model).options(
            joinedload(self.model.primary_thread),
            joinedload(self.model.assessments).joinedload(Assessment.recommended_actions)
        ).where(self.model.id == case_id)
        return self.db.scalars(query).unique().first()

    def get_workspace_detail(self, case_id: uuid.UUID) -> Optional[Case]:
        query = (
            select(self.model)
            .options(
                joinedload(self.model.owner_actor),
                joinedload(self.model.property)
                .joinedload(Property.leases)
                .joinedload(Lease.unit),
                joinedload(self.model.primary_thread)
                .joinedload(Thread.messages)
                .joinedload(Message.sender_actor)
                .joinedload(Actor.unit),
                joinedload(self.model.primary_thread)
                .joinedload(Thread.messages)
                .joinedload(Message.documents),
                joinedload(self.model.primary_thread).joinedload(Thread.audit_events),
                joinedload(self.model.primary_thread).joinedload(Thread.property),
                joinedload(self.model.assessments).joinedload(Assessment.recommended_actions),
                joinedload(self.model.assessments)
                .joinedload(Assessment.evidence)
                .joinedload(AssessmentEvidence.message)
                .joinedload(Message.sender_actor),
                joinedload(self.model.audit_events),
            )
            .where(self.model.id == case_id)
        )
        return self.db.scalars(query).unique().first()
