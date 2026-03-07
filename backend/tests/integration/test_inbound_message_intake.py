from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend.app.db.models.intake_event import IntakeEvent
from backend.app.db.models.message import Message


def test_inbound_message_intake_received_creates_canonical_message_and_event(client, db: Session):
    payload = {
        "source_label": "email",
        "correlation_key": "corr-001",
        "upstream_message_id": "mail-001",
        "upstream_thread_id": "thread-001",
        "body": "There is a leak in kitchen sink.",
        "sender_hints": {"display_name": "Jane Tenant", "email": "jane@example.com"},
        "attachments": [
            {
                "file_name": "photo.jpg",
                "mime_type": "image/jpeg",
                "storage_path": "attachments/photo.jpg",
            }
        ],
    }

    response = client.post("/api/v1/ingest/messages", json=payload)
    assert response.status_code == 201

    data = response.json()
    assert data["intake_status"] == "received"
    assert data["canonical_message_id"] is not None

    message = db.get(Message, data["canonical_message_id"])
    assert message is not None
    assert message.body == "There is a leak in kitchen sink."
    assert message.source_label == "email"
    assert message.correlation_key == "corr-001"
    assert message.intake_status == "received"
    assert message.raw_payload_json["source_label"] == "email"

    intake_event = db.get(IntakeEvent, data["intake_event_id"])
    assert intake_event is not None
    assert intake_event.status == "received"
    assert intake_event.canonical_message_id == message.id


def test_inbound_message_intake_duplicate_by_correlation_key(client, db: Session):
    payload = {
        "source_label": "portal",
        "correlation_key": "dup-correlation-01",
        "body": "Please check the heater.",
    }

    first = client.post("/api/v1/ingest/messages", json=payload)
    assert first.status_code == 201
    first_message_id = first.json()["canonical_message_id"]

    second = client.post("/api/v1/ingest/messages", json=payload)
    assert second.status_code == 200

    second_data = second.json()
    assert second_data["intake_status"] == "duplicate"
    assert second_data["duplicate_of_message_id"] == first_message_id

    message_count = db.scalar(select(func.count(Message.id)).where(Message.correlation_key == "dup-correlation-01"))
    assert message_count == 1


def test_inbound_message_intake_partial_when_attachment_metadata_invalid(client, db: Session):
    payload = {
        "source_label": "manual",
        "correlation_key": "partial-01",
        "body": "See attached for details.",
        "attachments": [
            {"mime_type": "application/pdf"}
        ],
    }

    response = client.post("/api/v1/ingest/messages", json=payload)
    assert response.status_code == 201

    data = response.json()
    assert data["intake_status"] == "partial_intake"
    assert data["reason_code"] == "invalid_attachment_metadata"

    message = db.get(Message, data["canonical_message_id"])
    assert message is not None
    assert message.intake_status == "partial_intake"
    assert message.intake_reasons_json == ["invalid_attachment_metadata"]


def test_inbound_message_intake_rejected_when_content_missing(client, db: Session):
    payload = {
        "source_label": "sms",
        "correlation_key": "reject-01",
        "body": "   ",
        "attachments": [],
    }

    response = client.post("/api/v1/ingest/messages", json=payload)
    assert response.status_code == 422

    data = response.json()
    assert data["intake_status"] == "rejected"
    assert data["canonical_message_id"] is None
    assert data["reason_code"] == "missing_message_content"

    event = db.get(IntakeEvent, data["intake_event_id"])
    assert event is not None
    assert event.status == "rejected"
    assert event.raw_payload_json["source_label"] == "sms"
