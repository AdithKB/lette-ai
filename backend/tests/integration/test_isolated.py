import uuid
import pytest
from unittest.mock import patch, MagicMock
from backend.app.workflows.triage.nodes import load_context, assess_thread
from backend.app.schemas.workflow.triage import TriageOutputSchema
from backend.app.domain.enums import UrgencyLevel
from backend.app.db.models.thread import Thread

def test_load_context_isolated(db):
    thread = Thread(id=uuid.uuid4(), external_thread_id="t1", current_status="active")
    db.add(thread)
    db.commit()
    
    state = {"thread_id": thread.id, "metadata": {"db": db}}
    res = load_context(state)
    assert res["context"]["external_thread_id"] == "t1"
    
def test_assess_thread_isolated(mock_llm):
    state = {
        "messages": [],
        "context": {}
    }
    res = assess_thread(state)
    assert "assessment" in res or "errors" in res
