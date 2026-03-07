import pytest
import uuid
from backend.app.db.models.case import Case
from backend.app.db.models.thread import Thread
from backend.app.domain.enums import UrgencyLevel

@pytest.fixture
def sample_queue_data(db):
    thread1 = Thread(
        id=uuid.uuid4(),
        external_thread_id="thread-high",
        summary_text="High priority issue",
        urgency_level=UrgencyLevel.HIGH
    )
    thread2 = Thread(
        id=uuid.uuid4(),
        external_thread_id="thread-low",
        summary_text="Low priority issue",
        urgency_level=UrgencyLevel.LOW
    )
    db.add_all([thread1, thread2])
    db.flush()
    
    case1 = Case(
        id=uuid.uuid4(),
        status="new",
        priority=UrgencyLevel.HIGH,
        primary_thread_id=thread1.id
    )
    case2 = Case(
        id=uuid.uuid4(),
        status="new",
        priority=UrgencyLevel.LOW,
        primary_thread_id=thread2.id
    )
    db.add_all([case1, case2])
    db.commit()
    return [case1, case2]

def test_list_queue_items(client, sample_queue_data):
    response = client.get("/api/v1/queue")
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert len(data["items"]) >= 2
    
    # Verify summary is present
    summaries = [item["summary"] for item in data["items"]]
    assert "High priority issue" in summaries
    assert "Low priority issue" in summaries

def test_filter_queue_by_urgency(client, sample_queue_data):
    response = client.get("/api/v1/queue?urgency=high")
    assert response.status_code == 200
    data = response.json()
    for item in data["items"]:
        assert item["urgency"] == "high"
    
    # Should only have 1 item if we only care about our sample data
    # but there might be other data in DB if not cleared
    assert any(item["summary"] == "High priority issue" for item in data["items"])
    assert not any(item["summary"] == "Low priority issue" for item in data["items"])
