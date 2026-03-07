import pytest
import uuid
from unittest.mock import patch, MagicMock

from backend.app.db.models.thread import Thread
from backend.app.db.models.message import Message
from backend.app.db.models.assessment import Assessment
from backend.app.db.models.recommended_action import RecommendedAction
from backend.app.workflows.triage.graph import run_triage
from backend.app.schemas.workflow.triage import TriageOutputSchema, RecommendedActionSchema
from backend.app.domain.enums import UrgencyLevel

@pytest.fixture
def thread_with_messages(db):
    thread = Thread(
        id=uuid.uuid4(),
        external_thread_id="test-ext-id",
        current_status="active"
    )
    db.add(thread)
    
    msg1 = Message(
        id=uuid.uuid4(),
        thread_id=thread.id,
        subject="Maintenance issue",
        body="Water is leaking in the bathroom.",
        thread_position=1
    )
    db.add(msg1)
    db.commit()
    return thread, msg1

@patch("backend.app.workflows.triage.nodes.get_model")
def test_run_triage_success(mock_get_model, db, thread_with_messages):
    thread, msg = thread_with_messages
    
    # Setup mock structured model response
    mock_llm = MagicMock()
    mock_get_model.return_value = mock_llm
    
    expected_output = TriageOutputSchema(
        topic="maintenance",
        intent="report_issue",
        sender_classification={"type": "tenant", "intent": "maintenance_request"},
        extracted_entities={"location": "bathroom", "issue": "water leak"},
        urgency=UrgencyLevel.CRITICAL,
        risk_tags=["water_damage"],
        summary="Bathroom water leak",
        rationale="Water leaks are critical per policy",
        missing_information=[],
        contradictions=[],
        policy_flags={"is_maintenance": True},
        recommended_actions=[
            RecommendedActionSchema(
                action_type="dispatch_contractor",
                description="Call emergency plumber",
                priority=1,
                suggested_owner="maintenance_team",
                due_target="1 hour"
            )
        ],
        evidence=[],
        confidence_score=1.0,
        review_required=False
    )
    
    mock_structured_llm = MagicMock()
    mock_structured_llm.invoke.return_value = expected_output
    mock_llm.with_structured_output.return_value = mock_structured_llm

    # Run workflow
    final_state = run_triage(thread.id, metadata={"db": db})
    
    # Assertions
    assert final_state["assessment"] == expected_output
    assert not final_state["errors"]
    
    # Verify persistence in DB
    assessment = db.query(Assessment).filter(Assessment.thread_id == thread.id).first()
    assert assessment is not None
    assert assessment.urgency_level == UrgencyLevel.CRITICAL
    assert assessment.summary_text == "Bathroom water leak"
    
    actions = db.query(RecommendedAction).filter(RecommendedAction.assessment_id == assessment.id).all()
    assert len(actions) == 1
    assert "Call emergency plumber" in actions[0].action_text
    
    # Verify Thread was updated
    db.refresh(thread)
    assert thread.urgency_level == UrgencyLevel.CRITICAL
    assert "water_damage" in thread.risk_tags_json
