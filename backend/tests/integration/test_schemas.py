import uuid
from datetime import datetime
import pytest
from pydantic import ValidationError

from backend.app.schemas.api.property import PropertyCreate
from backend.app.schemas.workflow.triage import TriageResult, SenderClassification, StructuredExtraction
from backend.app.domain.enums import ActorType, UrgencyLevel


def test_property_schema_valid():
    data = {
        "name": "Test Property",
        "external_id": "EXT-001",
        "property_type": "residential"
    }
    prop = PropertyCreate(**data)
    assert prop.name == "Test Property"


def test_triage_result_schema_valid():
    data = {
        "thread_id": uuid.uuid4(),
        "sender": {
            "display_name": "John Doe",
            "email": "john@example.com",
            "actor_type": ActorType.TENANT,
            "confidence_score": 0.95,
            "rationale": "Matches email in system"
        },
        "extraction": {
            "intent": "maintenance_request",
            "topic": "leaking_tap",
            "entities": {"unit": "101"},
            "dates": ["2026-03-07"],
            "monetary_amounts": []
        },
        "urgency": UrgencyLevel.MEDIUM,
        "risk_tags": ["maintenance"],
        "summary": "Tenant John Doe reports a leaking tap in unit 101.",
        "rationale": "Standard maintenance issue.",
        "recommended_actions": [
            {
                "action_text": "Dispatch plumber",
                "suggested_owner": "Maintenance Team",
                "priority": "medium",
                "rationale": "Prevent water damage"
            }
        ]
    }
    result = TriageResult(**data)
    assert result.urgency == UrgencyLevel.MEDIUM
    assert result.sender.actor_type == ActorType.TENANT


def test_triage_result_schema_invalid():
    data = {
        "thread_id": "not-a-uuid",
        "sender": {
            "actor_type": "invalid_type"
        }
    }
    with pytest.raises(ValidationError):
        TriageResult(**data)
