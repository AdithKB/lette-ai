"""Integration tests for the Group A triage workflow.

RED → GREEN → REFACTOR cycle following TDD discipline:
- These tests are written FIRST; all will fail until production code is added.
- Each test targets exactly one behaviour.
- LLM calls are mocked via unittest.mock.patch so tests are fast and deterministic.
"""

import uuid
from unittest.mock import MagicMock, patch
import pytest

from backend.app.db.models.thread import Thread
from backend.app.db.models.message import Message
from backend.app.schemas.workflow.triage import TriageOutputSchema, RecommendedActionSchema, TriageWorkflowInput
from backend.app.domain.enums import ActorType, MessageIntent, RiskTag, UrgencyLevel
from backend.app.workflows.triage.state import TriageState


@pytest.fixture
def triage_test_data(db):
    thread = Thread(
        id=uuid.uuid4(),
        external_thread_id="thread-triage",
        current_status="active"
    )
    db.add(thread)
    
    msg = Message(
        id=uuid.uuid4(),
        thread_id=thread.id,
        subject="Burst pipe",
        body="Water everywhere!",
        thread_position=1
    )
    db.add(msg)
    db.commit()
    return thread

# ---------------------------------------------------------------------------
# Phase 1 – Config and LLM wiring
# ---------------------------------------------------------------------------

def test_settings_has_google_api_key_field():
    from backend.app.core.config import Settings
    assert "google_api_key" in Settings.model_fields

def test_settings_has_langfuse_enabled_field():
    from backend.app.core.config import Settings
    assert "langfuse_enabled" in Settings.model_fields

def test_build_triage_graph_returns_compiled_graph():
    from backend.app.workflows.triage.graph import create_triage_graph
    graph = create_triage_graph()
    assert callable(getattr(graph, "invoke", None))

# ---------------------------------------------------------------------------
# API / Workflow Integration tests (Merged from upstream)
# ---------------------------------------------------------------------------

def test_trigger_triage_workflow(client, triage_test_data, mock_llm):
    thread = triage_test_data
    
    expected_output = TriageOutputSchema(
        topic="maintenance",
        intent="emergency_report",
        sender_classification={"type": "tenant", "intent": "emergency"},
        extracted_entities={"issue": "burst pipe"},
        urgency=UrgencyLevel.CRITICAL,
        risk_tags=["flood"],
        summary="Water emergency",
        rationale="Burst pipe is critical",
        policy_flags={"is_emergency": True},
        recommended_actions=[
            RecommendedActionSchema(
                action_type="dispatch",
                description="Send plumber now",
                priority=1
            )
        ],
        evidence=[]
    )
    mock_llm["structured"].invoke.return_value = expected_output
    
    # Needs to mock the db session for the background task
    response = client.post(f"/api/v1/threads/{thread.id}/triage")
    assert response.status_code == 202
    data = response.json()
    assert "workflow_run_id" in data


def test_workflow_logic_and_persistence(db, triage_test_data, mock_llm):
    thread = triage_test_data
    from backend.app.workflows.triage.graph import run_triage
    
    expected_output = TriageOutputSchema(
        topic="maintenance",
        intent="emergency_report",
        sender_classification={"type": "tenant", "intent": "emergency"},
        extracted_entities={"issue": "burst pipe"},
        urgency=UrgencyLevel.CRITICAL,
        risk_tags=["flood"],
        summary="Water emergency",
        rationale="Burst pipe is critical",
        policy_flags={"is_emergency": True},
        missing_information=[],
        contradictions=[],
        recommended_actions=[],
        evidence=[]
    )
    mock_llm["structured"].invoke.return_value = expected_output
    
    run_triage(thread.id, metadata={"db": db})
    
    from backend.app.db.models.assessment import Assessment
    assessment = db.query(Assessment).filter(Assessment.thread_id == thread.id).first()
    assert assessment is not None
    assert assessment.urgency_level == UrgencyLevel.CRITICAL
