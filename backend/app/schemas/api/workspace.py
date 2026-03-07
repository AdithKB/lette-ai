import uuid
from datetime import date, datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field

from backend.app.domain.enums import CaseStatus, UrgencyLevel


class TimelineEventType(str, Enum):
    INBOUND_MESSAGE = "inbound_message"
    TRIAGE_ASSESSMENT = "triage_assessment"
    RECOMMENDED_ACTION = "recommended_action"
    INTERNAL_NOTE = "internal_note"
    ACTION_RECORD = "action_record"
    OVERRIDE_MARKER = "override_marker"
    AUDIT_EVENT = "audit_event"


class TimelineEventSource(str, Enum):
    CUSTOMER = "customer"
    INTERNAL = "internal"
    SYSTEM = "system"


class TimelineEventEvidence(BaseModel):
    message_id: uuid.UUID
    message_sent_at: datetime
    snippet_text: str | None = None
    memory_reference: str | None = None


class TimelineEventReference(BaseModel):
    reference_type: str
    reference_id: uuid.UUID
    label: str


class TimelineEvent(BaseModel):
    event_id: str
    event_type: TimelineEventType
    source: TimelineEventSource
    occurred_at: datetime
    title: str
    description: str
    references: list[TimelineEventReference] = Field(default_factory=list)
    evidence: list[TimelineEventEvidence] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)


class WorkspaceLeaseContext(BaseModel):
    lease_id: uuid.UUID
    unit_id: uuid.UUID
    unit_label: str
    status: str
    start_date: date | None = None
    end_date: date | None = None


class WorkspaceActorContext(BaseModel):
    actor_id: uuid.UUID
    display_name: str
    actor_type: str
    role_title: str | None = None
    organization_name: str | None = None
    memory_references: list[str] = Field(default_factory=list)


class WorkspaceDocumentContext(BaseModel):
    document_id: uuid.UUID
    file_name: str
    ingestion_status: str
    entity_type: str
    entity_id: uuid.UUID


class WorkspaceTriageSummary(BaseModel):
    assessment_id: uuid.UUID
    urgency: UrgencyLevel
    summary: str | None = None
    rationale: str | None = None
    review_required: bool
    confidence_score: float
    missing_information: list[str] = Field(default_factory=list)
    contradictions: list[str] = Field(default_factory=list)
    risk_tags: list[str] = Field(default_factory=list)


class WorkspaceRecommendedAction(BaseModel):
    action_id: uuid.UUID
    assessment_id: uuid.UUID
    action_text: str
    suggested_owner: str | None = None
    status: str
    evidence: list[TimelineEventEvidence] = Field(default_factory=list)


class WorkspaceHeader(BaseModel):
    case_id: uuid.UUID
    thread_id: uuid.UUID | None = None
    status: CaseStatus
    priority: UrgencyLevel
    summary: str | None = None
    assigned_to: str | None = None
    review_required: bool
    opened_at: datetime
    updated_at: datetime


class WorkspaceContextPanel(BaseModel):
    property_id: uuid.UUID | None = None
    property_name: str | None = None
    thread_id: uuid.UUID | None = None
    thread_external_id: str | None = None
    leases: list[WorkspaceLeaseContext] = Field(default_factory=list)
    actors: list[WorkspaceActorContext] = Field(default_factory=list)
    documents: list[WorkspaceDocumentContext] = Field(default_factory=list)
    latest_triage: WorkspaceTriageSummary | None = None
    current_recommendations: list[WorkspaceRecommendedAction] = Field(default_factory=list)


class CaseWorkspaceDetail(BaseModel):
    header: WorkspaceHeader
    context: WorkspaceContextPanel
    timeline: list[TimelineEvent]


class TimelineEventCreateRequest(BaseModel):
    event_type: TimelineEventType
    actor_identity: str
    text: str
    metadata: dict[str, Any] = Field(default_factory=dict)


class TimelineEventCreateResponse(BaseModel):
    event_id: str
    created_at: datetime
