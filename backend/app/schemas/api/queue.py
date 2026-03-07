from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from uuid import UUID
from datetime import datetime
from backend.app.domain.enums import UrgencyLevel, CaseStatus

from backend.app.schemas.api.case import RecommendedAction

class QueueItem(BaseModel):
    case_id: UUID
    thread_id: Optional[UUID] = None
    priority_rank: int
    urgency: UrgencyLevel
    status: CaseStatus
    summary: str
    
    # Enhanced fields for Spec 05
    sender_name: str = "Unknown"
    sender_role: str = "unknown"
    property_name: Optional[str] = None
    unit_identifier: Optional[str] = None
    risk_tags: List[str] = []
    overall_confidence: float = 1.0
    review_required: bool = False
    unanswered_state: bool = False
    opened_at: datetime
    latest_message_at: Optional[datetime] = None
    
    # Priority reasons (FR-006)
    priority_reasons: List[str] = []
    
    # Extra data for detail view mapping
    extracted_dates: List[str] = []
    extracted_amounts: List[str] = []
    extracted_entities: List[str] = []
    urgency_rationale: Optional[str] = None
    reasoning: Optional[str] = None
    evidence_snippets: List[str] = []
    contradictions_detected: List[str] = []
    missing_information: List[str] = []
    is_mundane_question: bool = False
    auto_response_draft: Optional[str] = None
    knowledge_base_citations: List[str] = []
    recommended_actions: List[RecommendedAction] = []

class QueueList(BaseModel):
    items: List[QueueItem]

class DashboardSummary(BaseModel):
    total_open_cases: int
    critical_cases: int
    review_backlog: int
    aging_backlog: int # Cases older than 24h
    workload_by_property: Dict[str, int]
    risk_distribution: Dict[str, int]
