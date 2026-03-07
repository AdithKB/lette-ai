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
    metadata: Dict[str, Any] = Field(default_factory=dict)

class TriageOutputSchema(BaseModel):
    """Structured output from the triage workflow."""
    sender_classification: Dict[str, Any] = Field(description="Classification of the sender and intent")
    extracted_entities: Dict[str, Any] = Field(description="Entities like names, dates, amounts extracted")
    urgency: UrgencyLevel = Field(default=UrgencyLevel.LOW)
    risk_tags: List[str] = Field(default_factory=list)
    missing_information: List[str] = Field(default_factory=list, description="Information gaps that materially block recommended action")
    contradictions: List[str] = Field(default_factory=list, description="Contradictions against known facts, thread history, lease context, or prior promises")
    summary: str = Field(description="Concise summary of the situation")
    rationale: str = Field(description="Internal reasoning for classification and urgency")
    policy_flags: Dict[str, bool] = Field(default_factory=dict, description="Flags based on company policies")
    recommended_actions: List[RecommendedActionSchema] = Field(default_factory=list)
    evidence: List[AssessmentEvidenceSchema] = Field(default_factory=list)

class TriageWorkflowInput(BaseModel):
    thread_id: UUID
    # Optional context overrides
    force_refresh: bool = False
