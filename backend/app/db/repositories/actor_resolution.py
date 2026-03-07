import uuid
from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from backend.app.db.models.actor_resolution import (
    ActorResolutionCandidate,
    ActorResolutionCorrectionRule,
    ActorResolutionDecision,
)
from backend.app.db.repositories.base import BaseRepository


class ActorResolutionDecisionRepository(BaseRepository[ActorResolutionDecision]):
    def __init__(self, db: Session):
        super().__init__(ActorResolutionDecision, db)

    def get_by_message_id(self, message_id: uuid.UUID) -> Optional[ActorResolutionDecision]:
        stmt = (
            select(self.model)
            .options(joinedload(self.model.candidates))
            .where(self.model.message_id == message_id)
        )
        return self.db.scalars(stmt).unique().first()

    def remove_by_message_id(self, message_id: uuid.UUID) -> None:
        existing = self.get_by_message_id(message_id)
        if existing is None:
            return
        self.db.delete(existing)
        self.db.commit()


class ActorResolutionCandidateRepository(BaseRepository[ActorResolutionCandidate]):
    def __init__(self, db: Session):
        super().__init__(ActorResolutionCandidate, db)


class ActorResolutionCorrectionRepository(BaseRepository[ActorResolutionCorrectionRule]):
    def __init__(self, db: Session):
        super().__init__(ActorResolutionCorrectionRule, db)

    def get_active_by_sender_key(self, stable_sender_key: str) -> Optional[ActorResolutionCorrectionRule]:
        stmt = select(self.model).where(
            self.model.stable_sender_key == stable_sender_key,
            self.model.active.is_(True),
        )
        return self.db.scalars(stmt).first()

    def upsert_rule(
        self,
        *,
        stable_sender_key: str,
        actor_id: Optional[uuid.UUID],
        actor_type,
        property_id: Optional[uuid.UUID],
        unit_id: Optional[uuid.UUID],
        lease_id: Optional[uuid.UUID],
        reason: Optional[str],
        created_by: str,
        evidence_json: list,
    ) -> ActorResolutionCorrectionRule:
        existing = self.get_active_by_sender_key(stable_sender_key)
        payload = {
            "actor_id": actor_id,
            "actor_type": actor_type,
            "property_id": property_id,
            "unit_id": unit_id,
            "lease_id": lease_id,
            "reason": reason,
            "created_by": created_by,
            "evidence_json": evidence_json,
            "active": True,
        }
        if existing is None:
            return self.create(obj_in={"stable_sender_key": stable_sender_key, **payload})
        return self.update(db_obj=existing, obj_in=payload)
