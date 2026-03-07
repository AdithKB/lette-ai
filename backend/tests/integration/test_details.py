import pytest
import uuid
from backend.app.db.models.case import Case
from backend.app.db.models.thread import Thread
from backend.app.db.models.message import Message
from backend.app.db.models.actor import Actor
from backend.app.db.models.document import Document
from backend.app.domain.enums import UrgencyLevel, ActorType, IngestionStatus

@pytest.fixture
def detail_data(db):
    actor = Actor(
        id=uuid.uuid4(),
        display_name="John Doe",
        actor_type=ActorType.TENANT
    )
    db.add(actor)
    
    thread = Thread(
        id=uuid.uuid4(),
        external_thread_id="thread-detail",
        summary_text="Detail summary",
        urgency_level=UrgencyLevel.MEDIUM
    )
    db.add(thread)
    db.flush()
    
    msg = Message(
        id=uuid.uuid4(),
        thread_id=thread.id,
        sender_actor_id=actor.id,
        subject="Help needed",
        body="I need help with my faucet.",
        thread_position=1
    )
    db.add(msg)
    
    case = Case(
        id=uuid.uuid4(),
        status="new",
        priority=UrgencyLevel.MEDIUM,
        primary_thread_id=thread.id
    )
    db.add(case)
    
    doc = Document(
        id=uuid.uuid4(),
        entity_type="thread",
        entity_id=thread.id,
        file_name="lease.pdf",
        storage_path="/tmp/lease.pdf",
        ingestion_status=IngestionStatus.COMPLETED
    )
    db.add(doc)
    
    db.commit()
    return {"case": case, "thread": thread, "actor": actor, "document": doc}

def test_get_case_detail(client, detail_data):
    case = detail_data["case"]
    response = client.get(f"/api/v1/cases/{case.id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == str(case.id)
    assert len(data["thread_ids"]) == 1
    assert data["thread_ids"][0] == str(case.primary_thread_id)

def test_get_thread_detail(client, detail_data):
    thread = detail_data["thread"]
    response = client.get(f"/api/v1/threads/{thread.id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == str(thread.id)
    assert len(data["messages"]) == 1
    assert data["messages"][0]["body"] == "I need help with my faucet."

def test_get_entity_detail(client, detail_data):
    actor = detail_data["actor"]
    response = client.get(f"/api/v1/entities/{actor.id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == str(actor.id)
    assert data["display_name"] == "John Doe"

def test_get_document_detail(client, detail_data):
    doc = detail_data["document"]
    response = client.get(f"/api/v1/documents/{doc.id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == str(doc.id)
    assert data["file_name"] == "lease.pdf"
