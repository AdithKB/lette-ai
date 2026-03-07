from datetime import datetime, timedelta, timezone
from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.db.models.intake_event import IntakeEvent
from backend.app.db.repositories.base import BaseRepository
from backend.app.domain.enums import IntakeStatus


class IntakeEventRepository(BaseRepository[IntakeEvent]):
    def __init__(self, db: Session):
        super().__init__(IntakeEvent, db)

    def get_recent_by_correlation_key(
        self,
        correlation_key: str,
        *,
        window_days: int = 30,
    ) -> Optional[IntakeEvent]:
        cutoff = datetime.now(timezone.utc) - timedelta(days=window_days)
        query = (
            select(self.model)
            .where(self.model.correlation_key == correlation_key)
            .where(self.model.created_at >= cutoff)
            .where(
                self.model.status.in_(
                    [
                        IntakeStatus.RECEIVED.value,
                        IntakeStatus.PARTIAL_INTAKE.value,
                        IntakeStatus.DUPLICATE.value,
                    ]
                )
            )
            .order_by(self.model.created_at.desc())
        )
        return self.db.scalars(query).first()
