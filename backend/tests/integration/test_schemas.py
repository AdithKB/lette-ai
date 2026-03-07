import uuid
import pytest
from pydantic import ValidationError

from backend.app.schemas.workflow.triage import TriageOutputSchema, RecommendedActionSchema
from backend.app.domain.enums import UrgencyLevel


def test_triage_output_schema_valid():
    data = {
        "topic": "maintenance",
        "intent": "report_issue",
        "sender_classification": {"type": "tenant"},
        "extracted_entities": {"unit": "101"},
        "urgency": UrgencyLevel.MEDIUM,
        "risk_tags": ["maintenance"],
        "summary": "Leaking tap",
        "rationale": "Standard maintenance issue.",
        "policy_flags": {"is_maintenance": True},
        "recommended_actions": [
            {
                "action_type": "dispatch",
                "description": "Send plumber",
                "priority": 1,
                "metadata": {}
            }
        ],
        "missing_information": [],
        "contradictions": [],
        "evidence": []
    }
    result = TriageOutputSchema(**data)
    assert result.urgency == UrgencyLevel.MEDIUM
    assert result.summary == "Leaking tap"


def test_triage_result_schema_invalid():
    data = {
        "urgency": "invalid_urgency"
    }
    with pytest.raises(ValidationError):
        TriageOutputSchema(**data)
