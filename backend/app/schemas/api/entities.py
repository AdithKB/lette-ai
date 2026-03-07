import uuid
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field

from backend.app.domain.enums import ActorResolutionSource, ActorResolutionStatus, ActorType

class EntityDetail(BaseModel):
    id: uuid.UUID
    entity_type: str
    display_name: str
    history_summary: Optional[str] = None


class ActorResolutionEvidenceRecord(BaseModel):
    kind: str
    detail: str
    score_delta: float


class ActorResolutionCandidateRecord(BaseModel):
    rank: int
    actor_id: Optional[uuid.UUID] = None
    actor_type: ActorType = ActorType.UNKNOWN
    property_id: Optional[uuid.UUID] = None
    unit_id: Optional[uuid.UUID] = None
    lease_id: Optional[uuid.UUID] = None
    display_name: Optional[str] = None
    organization_name: Optional[str] = None
    confidence_score: float
    selected: bool
    evidence: List[ActorResolutionEvidenceRecord] = Field(default_factory=list)


class ActorResolutionDetail(BaseModel):
    id: uuid.UUID
    message_id: uuid.UUID
    stable_sender_key: Optional[str] = None
    status: ActorResolutionStatus
    resolution_source: ActorResolutionSource
    resolved_actor_id: Optional[uuid.UUID] = None
    resolved_actor_type: ActorType
    resolved_property_id: Optional[uuid.UUID] = None
    resolved_unit_id: Optional[uuid.UUID] = None
    resolved_lease_id: Optional[uuid.UUID] = None
    confidence_score: float
    ambiguity_flag: bool
    requires_review: bool
    evidence: List[ActorResolutionEvidenceRecord] = Field(default_factory=list)
    candidates: List[ActorResolutionCandidateRecord] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime


class ActorResolutionCorrectionRequest(BaseModel):
    stable_sender_key: str
    actor_id: Optional[uuid.UUID] = None
    actor_type: ActorType = ActorType.UNKNOWN
    property_id: Optional[uuid.UUID] = None
    unit_id: Optional[uuid.UUID] = None
    lease_id: Optional[uuid.UUID] = None
    reason: Optional[str] = None
    created_by: str


class ActorResolutionCorrectionRecord(BaseModel):
    id: uuid.UUID
    stable_sender_key: str
    actor_id: Optional[uuid.UUID] = None
    actor_type: ActorType
    property_id: Optional[uuid.UUID] = None
    unit_id: Optional[uuid.UUID] = None
    lease_id: Optional[uuid.UUID] = None
    reason: Optional[str] = None
    created_by: str
    active: bool
    created_at: datetime
    updated_at: datetime
