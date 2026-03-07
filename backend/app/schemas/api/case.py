import uuid
from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field

from backend.app.domain.enums import CaseStatus, CaseType, UrgencyLevel
from backend.app.schemas.shared.common import BaseDomainModel

class AssessmentSummary(BaseModel):
    id: uuid.UUID
    urgency: UrgencyLevel
    summary: str
    rationale: str

class RecommendedAction(BaseModel):
    id: uuid.UUID
    action_text: str
    suggested_owner: Optional[str] = None
    status: str

class CaseDetail(BaseModel):
    id: uuid.UUID
    status: str
    priority: UrgencyLevel
    summary: Optional[str] = None
    thread_ids: List[uuid.UUID]
    assessments: List[AssessmentSummary]
    actions: List[RecommendedAction]

class CaseStatusUpdateRequest(BaseModel):
    status: str
    actor_identity: str
