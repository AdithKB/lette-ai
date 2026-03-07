import pytest
import uuid
from backend.app.db.models.case import Case
from backend.app.db.models.thread import Thread
from backend.app.db.models.assessment import Assessment
from backend.app.domain.enums import UrgencyLevel

@pytest.fixture
def review_data(db):
    thread = Thread(
        id=uuid.uuid4(),
        external_thread_id="thread-review",
        urgency_level=UrgencyLevel.LOW
    )
    db.add(thread)
    db.flush()
    
    case = Case(
        id=uuid.uuid4(),
        status="new",
        priority=UrgencyLevel.LOW,
        primary_thread_id=thread.id
    )
    db.add(case)
    
    assessment = Assessment(
        id=uuid.uuid4(),
        thread_id=thread.id,
        urgency_level=UrgencyLevel.LOW,
        summary_text="Initial summary"
    )
    db.add(assessment)
    
    db.commit()
    return {"case": case, "thread": thread, "assessment": assessment}

def test_update_case_status(client, review_data):
    case = review_data["case"]
    response = client.patch(
        f"/api/v1/cases/{case.id}/status",
        json={"status": "resolved", "actor_identity": "admin"}
    )
    assert response.status_code == 200
    assert response.json()["status"] == "resolved"

def test_create_override(client, review_data):
    assessment = review_data["assessment"]
    response = client.post(
        "/api/v1/overrides",
        json={
            "target_type": "assessment",
            "target_id": str(assessment.id),
            "editor_identity": "manager",
            "reason": "AI missed the urgency",
            "override_payload": {"urgency_level": "high"}
        }
    )
    assert response.status_code == 201
    data = response.json()
    assert data["target_id"] == str(assessment.id)
    assert data["editor_identity"] == "manager"
