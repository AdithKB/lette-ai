import pytest
import uuid
from unittest.mock import patch, MagicMock
from datetime import datetime, timezone

from backend.app.db.models.thread import Thread
from backend.app.db.models.message import Message
from backend.app.db.models.actor import Actor
from backend.app.workflows.triage.graph import run_triage
from backend.app.schemas.workflow.triage import TriageOutputSchema, RecommendedActionSchema
from backend.app.domain.enums import UrgencyLevel, ActorType

@pytest.fixture
def actor_with_memory(db):
    actor = Actor(
        id=uuid.uuid4(),
        display_name="John Tenant",
        email="john@example.com",
        actor_type=ActorType.TENANT,
        memory_json={"fact_prior_leak": "Kitchen sink leaked in Jan 2026", "preferred_contact": "Email"}
    )
    db.add(actor)
    db.commit()
    return actor

@pytest.fixture
def thread_with_actor_message(db, actor_with_memory):
    thread = Thread(
        id=uuid.uuid4(),
        external_thread_id="test-thread-memory",
        current_status="active"
    )
    db.add(thread)
    
    msg = Message(
        id=uuid.uuid4(),
        thread_id=thread.id,
        sender_actor_id=actor_with_memory.id,
        subject="Another leak",
        body="The bathroom sink is leaking now. Just like the kitchen one last month.",
        thread_position=1,
        sent_at=datetime.now(timezone.utc)
    )
    db.add(msg)
    db.commit()
    return thread, actor_with_memory, msg

@patch("backend.app.workflows.triage.nodes.get_model")
def test_per_user_memory_workflow(mock_get_model, db, thread_with_actor_message):
    thread, actor, msg = thread_with_actor_message
    
    # Setup mock LLM
    mock_llm = MagicMock()
    mock_get_model.return_value = mock_llm
    
    expected_output = TriageOutputSchema(
        topic="maintenance",
        intent="report_issue",
        sender_classification={"name": "John Tenant", "role": "tenant"},
        extracted_entities={"location": "bathroom", "issue": "sink leak", "comparison": "kitchen leak"},
        urgency=UrgencyLevel.MEDIUM,
        risk_tags=["water_damage"],
        summary="Bathroom sink leak, similar to prior kitchen leak",
        rationale="Repeat maintenance issue noted in memory",
        missing_information=[],
        contradictions=[],
        policy_flags={},
        recommended_actions=[],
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
    
    # Verify memory was passed to LLM (check calls to invoke)
    # The second message should be the memory message
    calls = mock_structured_llm.invoke.call_args_list
    assert len(calls) > 0
    input_messages = calls[0][0][0]
    
    # Check if a message with "PAST USER MEMORY" was included
    memory_msg = next((m for m in input_messages if "PAST USER MEMORY" in m.content), None)
    assert memory_msg is not None
    assert "Kitchen sink leaked in Jan 2026" in memory_msg.content
    assert "Preferred contact: Email" in memory_msg.content or "preferred_contact: Email" in memory_msg.content

    # Verify memory was updated in DB
    db.expire_all()
    updated_actor = db.get(Actor, actor.id)
    assert updated_actor.memory_json["last_topic"] == "maintenance"
    assert updated_actor.memory_json["fact_location"] == "bathroom"
    assert updated_actor.memory_json["fact_issue"] == "sink leak"
    assert "updated_at" in updated_actor.memory_json
