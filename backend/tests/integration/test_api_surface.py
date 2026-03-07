import pytest
import uuid
from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app.api.dependencies import get_db
from backend.app.db.models.case import Case
from backend.app.db.models.thread import Thread
from backend.app.domain.enums import UrgencyLevel

client = TestClient(app)

@pytest.fixture(autouse=True)
def override_get_db(db):
    app.dependency_overrides[get_db] = lambda: db
    yield
    app.dependency_overrides.clear()

@pytest.fixture
def sample_case(db):
    thread = Thread(
        id=uuid.uuid4(),
        external_thread_id="thread-1",
        summary_text="Leaking roof",
        urgency_level=UrgencyLevel.HIGH
    )
    db.add(thread)
    db.flush()
    
    case = Case(
        id=uuid.uuid4(),
        status="new",
        priority=UrgencyLevel.HIGH,
        primary_thread_id=thread.id
    )
    db.add(case)
    db.commit()
    return case, thread

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

def test_get_queue(db, sample_case):
    response = client.get("/api/v1/queue")
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert len(data["items"]) >= 1
    assert data["items"][0]["summary"] == "Leaking roof"

def test_get_case_detail(db, sample_case):
    case, _ = sample_case
    response = client.get(f"/api/v1/cases/{case.id}")
    assert response.status_code == 200
    assert response.json()["id"] == str(case.id)

def test_update_case_status(db, sample_case):
    case, _ = sample_case
    response = client.patch(
        f"/api/v1/cases/{case.id}/status",
        json={"status": "in_progress", "actor_identity": "test-user"}
    )
    assert response.status_code == 200
    assert response.json()["status"] == "in_progress"

def test_get_thread_detail(db, sample_case):
    _, thread = sample_case
    response = client.get(f"/api/v1/threads/{thread.id}")
    assert response.status_code == 200
    assert response.json()["id"] == str(thread.id)
