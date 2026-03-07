import pytest
import uuid
from backend.app.db.models.thread import Thread
from backend.app.db.models.message import Message
from backend.app.schemas.workflow.triage import TriageOutputSchema, RecommendedActionSchema
from backend.app.domain.enums import UrgencyLevel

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

def test_trigger_triage_workflow(client, triage_test_data, mock_llm):
    thread = triage_test_data
    
    # Setup mock response
    expected_output = TriageOutputSchema(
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
    
    # Trigger via API
    response = client.post(f"/api/v1/threads/{thread.id}/triage")
    assert response.status_code == 202
    data = response.json()
    assert "workflow_run_id" in data
    assert data["status"] == "accepted"
    
    # Since it's backgrounded in the route, we can't easily wait for it in a pure integration test
    # without mocking BackgroundTasks or using a sync version for tests.
    # In our implementation, we used BackgroundTasks.add_task(run_triage, ...)
    
    # For integration testing of the workflow itself, we can call run_triage directly
    from backend.app.workflows.triage import run_triage
    
    # We pass the db session in metadata so it uses the test DB
    result = run_triage(thread.id, metadata={"db": client.app.dependency_overrides[next(iter(client.app.dependency_overrides))]() if client.app.dependency_overrides else None})
    # Wait, the client fixture already overrides get_db. 
    # But run_triage in graph.py uses SessionLocal() unless db is in metadata.
    
    # Let's fix the call to run_triage in the test to use the provided db session
    from sqlalchemy.orm import Session
    def get_test_db():
        # This is a bit hacky but works for the test
        return client.app.dependency_overrides.get(next(iter(client.app.dependency_overrides.keys())))()

    # Re-running with explicit DB session passed in metadata
    # (Checking the graph.py implementation of run_triage again)
    # run_triage(thread_id, workflow_run_id, metadata)
    
    # The actual test should probably be:
    # 1. Trigger API (returns 202)
    # 2. Verify we can run the workflow logic manually and it persists.
    
def test_workflow_logic_and_persistence(db, triage_test_data, mock_llm):
    thread = triage_test_data
    from backend.app.workflows.triage import run_triage
    
    expected_output = TriageOutputSchema(
        sender_classification={"type": "tenant", "intent": "emergency"},
        extracted_entities={"issue": "burst pipe"},
        urgency=UrgencyLevel.CRITICAL,
        risk_tags=["flood"],
        summary="Water emergency",
        rationale="Burst pipe is critical",
        policy_flags={"is_emergency": True},
        recommended_actions=[],
        evidence=[]
    )
    mock_llm["structured"].invoke.return_value = expected_output
    
    # Run the workflow with the test DB session
    run_triage(thread.id, metadata={"db": db})
    
    # Verify persistence
    from backend.app.db.models.assessment import Assessment
    assessment = db.query(Assessment).filter(Assessment.thread_id == thread.id).first()
    assert assessment is not None
    assert assessment.urgency_level == UrgencyLevel.CRITICAL
    
    # Verify thread update
    db.refresh(thread)
    assert thread.urgency_level == UrgencyLevel.CRITICAL
    assert thread.summary_text == "Water emergency"
