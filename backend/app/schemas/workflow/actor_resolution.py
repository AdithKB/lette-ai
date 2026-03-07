import uuid
from typing import List, Optional

from pydantic import BaseModel, Field

from backend.app.domain.enums import ActorResolutionSource, ActorResolutionStatus, ActorType


class SenderHints(BaseModel):
    email: Optional[str] = None
    name: Optional[str] = None
    company: Optional[str] = None
    role: Optional[str] = None
    unit: Optional[str] = None
    actor_type: ActorType = ActorType.UNKNOWN
    raw: dict = Field(default_factory=dict)


class ResolutionEvidence(BaseModel):
    kind: str
    detail: str
    score_delta: float


class CandidateMatch(BaseModel):
    actor_id: Optional[uuid.UUID] = None
    actor_type: ActorType = ActorType.UNKNOWN
    property_id: Optional[uuid.UUID] = None
    unit_id: Optional[uuid.UUID] = None
    lease_id: Optional[uuid.UUID] = None
    display_name: Optional[str] = None
    organization_name: Optional[str] = None
    confidence_score: float
    evidence: List[ResolutionEvidence] = Field(default_factory=list)


class ActorResolutionResult(BaseModel):
    stable_sender_key: Optional[str] = None
    status: ActorResolutionStatus = ActorResolutionStatus.UNKNOWN
    source: ActorResolutionSource = ActorResolutionSource.AUTOMATED
    resolved_actor_id: Optional[uuid.UUID] = None
    resolved_actor_type: ActorType = ActorType.UNKNOWN
    resolved_property_id: Optional[uuid.UUID] = None
    resolved_unit_id: Optional[uuid.UUID] = None
    resolved_lease_id: Optional[uuid.UUID] = None
    confidence_score: float = 0.0
    ambiguity_flag: bool = False
    requires_review: bool = False
    evidence: List[ResolutionEvidence] = Field(default_factory=list)
    candidates: List[CandidateMatch] = Field(default_factory=list)
