import uuid
from datetime import datetime
from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field

from backend.app.domain.enums import ActorResolutionSource, ActorResolutionStatus, ActorType

class EntityDetail(BaseModel):
    id: uuid.UUID
    entity_type: str
    display_name: str
    history_summary: Optional[str] = None


class EntityWorkspaceType(str, Enum):
    TENANT = "tenant"
    LANDLORD = "landlord"
    CONTRACTOR = "contractor"
    PROPERTY = "property"
    UNIT = "unit"
    LEASE = "lease"


class EntitySnapshot(BaseModel):
    open_case_count: int
    linked_case_count: int
    linked_thread_count: int
    recent_message_count: int
    linked_document_count: int
    unresolved_uncertainty_count: int


class EntityKeyFact(BaseModel):
    label: str
    value: str
    source: str
    uncertain: bool = False


class EntityRelationshipRecord(BaseModel):
    entity_type: EntityWorkspaceType
    entity_id: uuid.UUID
    display_name: str
    relationship: str


class EntityCaseRecord(BaseModel):
    case_id: uuid.UUID
    status: str
    priority: str
    summary: Optional[str] = None
    thread_id: Optional[uuid.UUID] = None
    opened_at: datetime
    closed_at: Optional[datetime] = None


class EntityCommunicationRecord(BaseModel):
    message_id: uuid.UUID
    thread_id: uuid.UUID
    sent_at: datetime
    sender_actor_id: Optional[uuid.UUID] = None
    sender_display: str
    subject: Optional[str] = None
    body_preview: str


class EntityDocumentRecord(BaseModel):
    document_id: uuid.UUID
    file_name: str
    entity_type: str
    entity_id: uuid.UUID
    source_message_id: Optional[uuid.UUID] = None
    ingestion_status: str


class EntityUncertaintyRecord(BaseModel):
    kind: str
    detail: str
    source: str
    created_at: Optional[datetime] = None


class EntityCorrectionRecord(BaseModel):
    correction_id: uuid.UUID
    stable_sender_key: str
    reason: Optional[str] = None
    created_by: str
    created_at: datetime
    updated_at: datetime


class EntityWorkspaceDetail(BaseModel):
    entity_type: EntityWorkspaceType
    entity_id: uuid.UUID
    display_name: str
    subtitle: Optional[str] = None
    snapshot: EntitySnapshot
    key_facts: List[EntityKeyFact] = Field(default_factory=list)
    related_entities: List[EntityRelationshipRecord] = Field(default_factory=list)
    linked_cases: List[EntityCaseRecord] = Field(default_factory=list)
    recent_communication: List[EntityCommunicationRecord] = Field(default_factory=list)
    linked_documents: List[EntityDocumentRecord] = Field(default_factory=list)
    uncertainties: List[EntityUncertaintyRecord] = Field(default_factory=list)
    corrections: List[EntityCorrectionRecord] = Field(default_factory=list)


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
