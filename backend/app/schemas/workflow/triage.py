from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from uuid import UUID
from backend.app.domain.enums import UrgencyLevel, EvidenceKind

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
    risk_tags: List[str] = Field(description="Risk categories: habitability, safety, legal, financial, reputational")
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
    # Optional context overrides
    force_refresh: bool = False
