import uuid
from backend.app.db.session import SessionLocal
from backend.app.db.models.thread import Thread
from backend.app.db.models.message import Message
from backend.app.workflows.triage.graph import run_triage

def run_debug():
    db = SessionLocal()
    thread = Thread(id=uuid.uuid4(), external_thread_id="test", current_status="active")
    msg = Message(id=uuid.uuid4(), thread_id=thread.id, subject="Test", body="Test", thread_position=1)
    db.add(thread)
    db.add(msg)
    db.commit()

    print("DB setup done")
    try:
        from unittest.mock import patch, MagicMock
        with patch("backend.app.workflows.triage.nodes.get_model") as mock_get_model:
            mock_model = MagicMock()
            mock_struct = MagicMock()
            from backend.app.schemas.workflow.triage import TriageOutputSchema
            from backend.app.domain.enums import UrgencyLevel
            
            mock_struct.invoke.return_value = TriageOutputSchema(
                sender_classification={"type": "tenant", "intent": "emergency"},
                extracted_entities={"issue": "burst pipe"},
                urgency=UrgencyLevel.CRITICAL,
                summary="Test",
                rationale="Test",
                policy_flags={},
                recommended_actions=[],
                evidence=[]
            )
            mock_model.with_structured_output.return_value = mock_struct
            mock_get_model.return_value = mock_model
            
            print("Running triage...")
            res = run_triage(thread.id, metadata={"db": db})
            print("Done!", res)
    finally:
        db.close()

if __name__ == "__main__":
    run_debug()
