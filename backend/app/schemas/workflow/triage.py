"""Triage workflow schemas.

Contains both:
- Team's internal workflow schemas (TriageOutputSchema, etc.)
- Frontend-facing schemas (TriageResult, AuditLogEntry, etc.) mirroring types.ts
"""

import uuid
from datetime import datetime
from enum import Enum
from typing import Dict, Any, List, Literal, Optional

from pydantic import BaseModel, Field
from uuid import UUID

from backend.app.domain.enums import (
    EvidenceKind,
    MessageIntent,
    RiskTag,
    SenderRole,
    UrgencyLevel,
)


# --- Team's internal workflow schemas ---


class AssessmentEvidenceSchema(BaseModel):
    message_id: UUID
    evidence_kind: EvidenceKind = EvidenceKind.TEXT_SNIPPET
    snippet_text: Optional[str] = None


class RecommendedActionSchema(BaseModel):
    action_type: str
    description: str
    priority: int = 1
    suggested_owner: Optional[str] = Field(None, description="Suggested owner/team for the action")
    due_target: Optional[str] = Field(None, description="Target timeframe or deadline for the action")
    metadata: Dict[str, Any] = Field(default_factory=dict)


class TriageOutputSchema(BaseModel):
    """Structured output from the triage workflow aligned with Spec 04."""
    topic: str = Field(description="High-level topic of the thread (e.g., maintenance, payment, legal)")
    intent: str = Field(description="Primary intent of the latest message")
    sender_classification: Dict[str, Any] = Field(description="Classification of the sender (type, name, role)")
    extracted_entities: Dict[str, Any] = Field(description="Concrete operational fields (dates, unit references, amounts, etc.)")
    urgency: UrgencyLevel = Field(default=UrgencyLevel.LOW)
    risk_tags: List[str] = Field(default_factory=list, description="Risk categories: habitability, safety, legal, financial, reputational")
    summary: str = Field(description="Concise operational summary")
    rationale: str = Field(description="Explicit rationale grounded in evidence for urgency, risk, and recommendations")
    missing_information: List[str] = Field(default_factory=list, description="Explicit items blocking confident or executable action")
    contradictions: List[Dict[str, Any]] = Field(default_factory=list, description="Contradictions against known facts, history, or policies")
    policy_flags: Dict[str, bool] = Field(default_factory=dict, description="Flags based on company policies")
    recommended_actions: List[RecommendedActionSchema] = Field(default_factory=list)
    evidence: List[AssessmentEvidenceSchema] = Field(default_factory=list, description="Snippets from messages or memory supporting the triage")
    confidence_score: float = Field(default=1.0, description="Overall confidence in the triage assessment")
    review_required: bool = Field(default=False, description="Flag for manual review if confidence is low or risk is high")


class TriageWorkflowInput(BaseModel):
    thread_id: UUID
    force_refresh: bool = False


# --- Frontend-facing schemas (mirrors frontend/src/types.ts) ---


class RecommendedAction(BaseModel):
    model_config = {"populate_by_name": True}
    action: str
    owner: str = Field(default="Property Manager")
    due_urgency: str = Field(default="medium", alias="time_urgency")


class TriageResult(BaseModel):
    """Matches the TriageResult interface in frontend/src/types.ts."""

    id: str = Field(default_factory=lambda: f"tr-{uuid.uuid4().hex[:8]}")
    sender_name: str
    sender_role: SenderRole
    sender_confidence: float
    property_name: Optional[str] = None
    unit_identifier: Optional[str] = None
    intent: MessageIntent
    topic_summary: str
    extracted_dates: list[str] = Field(default_factory=list)
    extracted_amounts: list[str] = Field(default_factory=list)
    extracted_entities: list[str] = Field(default_factory=list)
    urgency: UrgencyLevel
    risk_tags: list[RiskTag] = Field(default_factory=list)
    urgency_rationale: str
    overall_confidence: float
    recommended_actions: list[RecommendedAction] = Field(default_factory=list)
    is_mundane_question: bool = False
    auto_response_draft: Optional[str] = None
    knowledge_base_citations: list[str] = Field(default_factory=list)
    reasoning: str
    evidence_snippets: list[str] = Field(default_factory=list)
    memory_references: list[str] = Field(default_factory=list)
    contradictions_detected: list[str] = Field(default_factory=list)
    missing_information: list[str] = Field(default_factory=list)
    original_subject: str = ""
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")


class AuditLogEntry(BaseModel):
    """Matches the AuditLogEntry interface in frontend/src/types.ts."""

    id: str
    thread_id: str
    timestamp_utc: str
    message_summary: str
    sender_role: str
    intent: str
    urgency_level: str
    risk_tags: list[str] = Field(default_factory=list)
    confidence_score: float
    autonomy_threshold_at_decision: float
    routing_decision: Literal["AUTO_TRIAGED", "HUMAN_REVIEW_REQUIRED"]
    recommended_action: str
    human_override: Optional[str] = None
    final_action_taken: Optional[str] = None
    manager_id: Optional[str] = None


class KnowledgeBaseEntry(BaseModel):
    """Matches the KnowledgeBaseEntry interface in frontend/src/types.ts."""

    id: str
    property_id: str
    category: str
    question: str
    answer: str


class ProcessMessageRequest(BaseModel):
    """Request body for POST /api/messages/process."""

    message: str
    property_id: str


class MessageMode(str, Enum):
    TRIAGE = "triage"
    QUESTION = "question"


class AnswerSource(BaseModel):
    """A source cited in the AI answer."""
    type: str  # "knowledge_base", "triage_result", "audit_log"
    summary: str


class AnswerResult(BaseModel):
    """Response for manager Q&A questions."""
    id: str = Field(default_factory=lambda: f"ans-{uuid.uuid4().hex[:8]}")
    mode: Literal["question"] = "question"
    answer: str
    sources: list[AnswerSource] = Field(default_factory=list)
    suggested_followups: list[str] = Field(default_factory=list)
    property_name: str
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")


class ProcessMessageResponse(BaseModel):
    """Union response — wraps either a TriageResult or AnswerResult."""
    mode: str  # "triage" or "question"
    triage: Optional[TriageResult] = None
    answer: Optional[AnswerResult] = None
