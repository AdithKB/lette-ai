import uuid
from typing import List, Optional
from pydantic import BaseModel, Field

from backend.app.domain.enums import UrgencyLevel, ActorType


class SenderClassification(BaseModel):
    display_name: Optional[str] = None
    email: Optional[str] = None
    actor_type: ActorType
    confidence_score: float
    rationale: str


class StructuredExtraction(BaseModel):
    intent: str
    topic: str
    entities: dict = Field(default_factory=dict)
    dates: List[str] = Field(default_factory=list)
    monetary_amounts: List[dict] = Field(default_factory=list)


class RecommendedAction(BaseModel):
    action_text: str
    suggested_owner: str
    priority: str
    rationale: str


class TriageResult(BaseModel):
    thread_id: uuid.UUID
    sender: SenderClassification
    extraction: StructuredExtraction
    urgency: UrgencyLevel
    risk_tags: List[str] = Field(default_factory=list)
    summary: str
    rationale: str
    recommended_actions: List[RecommendedAction] = Field(default_factory=list)
