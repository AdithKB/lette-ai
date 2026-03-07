import uuid
from typing import Dict, Any
from sqlalchemy.orm import Session

from backend.app.db.models.override import Override
from backend.app.db.repositories.base import BaseRepository

class OverrideRepository(BaseRepository[Override]):
    def __init__(self, db: Session):
        super().__init__(Override, db)

    def create_override(
        self,
        target_type: str,
        target_id: uuid.UUID,
        editor_identity: str,
        reason: str,
        override_payload: Dict[str, Any]
    ) -> Override:
        override = Override(
            target_type=target_type,
            target_id=target_id,
            editor_identity=editor_identity,
            reason=reason,
            override_payload_json=override_payload
        )
        self.db.add(override)
        self.db.commit()
        self.db.refresh(override)
        return override
