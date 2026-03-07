import uuid
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field

from backend.app.domain.enums import CaseStatus, CaseType, UrgencyLevel
from backend.app.schemas.shared.common import BaseDomainModel


class CaseBase(BaseModel):
    case_type: CaseType = CaseType.OTHER
    status: CaseStatus = CaseStatus.NEW
    priority: UrgencyLevel = UrgencyLevel.LOW
    owner_actor_id: Optional[uuid.UUID] = None
    primary_thread_id: Optional[uuid.UUID] = None
    property_id: Optional[uuid.UUID] = None
    summary_text: Optional[str] = None
    opened_at: Optional[datetime] = None
    closed_at: Optional[datetime] = None


class CaseCreate(CaseBase):
    pass


class CaseUpdate(BaseModel):
    case_type: Optional[CaseType] = None
    status: Optional[CaseStatus] = None
    priority: Optional[UrgencyLevel] = None
    owner_actor_id: Optional[uuid.UUID] = None
    summary_text: Optional[str] = None
    closed_at: Optional[datetime] = None


class Case(CaseBase, BaseDomainModel):
    pass
