import uuid
from datetime import datetime, timedelta, timezone

import pytest

from backend.app.db.models.actor import Actor
from backend.app.db.models.assessment import Assessment, AssessmentEvidence
from backend.app.db.models.audit_event import AuditEvent
from backend.app.db.models.case import Case
from backend.app.db.models.document import Document
from backend.app.db.models.lease import Lease
from backend.app.db.models.message import Message
from backend.app.db.models.property import Property
from backend.app.db.models.recommended_action import RecommendedAction
from backend.app.db.models.thread import Thread
from backend.app.db.models.unit import Unit
from backend.app.domain.enums import (
    ActionStatus,
    ActorType,
    AggregateType,
    CaseStatus,
    EventType,
    IngestionStatus,
    UrgencyLevel,
)


@pytest.fixture
def workspace_data(db):
    now = datetime.now(timezone.utc)
    property_record = Property(
        id=uuid.uuid4(),
        name="Oak Court",
        property_type="residential",
    )
    unit = Unit(
        id=uuid.uuid4(),
        property_id=property_record.id,
        unit_label="Apt 4B",
    )
    lease = Lease(
        id=uuid.uuid4(),
        property_id=property_record.id,
        unit_id=unit.id,
        status="active",
    )
    manager = Actor(
        id=uuid.uuid4(),
        display_name="Maeve Manager",
        actor_type=ActorType.INTERNAL,
        memory_json={"handoff_note": "Escalate recurring leak complaints"},
    )
    tenant = Actor(
        id=uuid.uuid4(),
        display_name="John Tenant",
        actor_type=ActorType.TENANT,
        unit_id=unit.id,
        property_id=property_record.id,
        memory_json={"prior_issue": "Missed contractor slot last week"},
    )
    thread = Thread(
        id=uuid.uuid4(),
        property_id=property_record.id,
        external_thread_id="thread-workspace-1",
        summary_text="Heating complaint with missed contractor visit",
        urgency_level=UrgencyLevel.HIGH,
        latest_message_at=now - timedelta(minutes=1),
    )
    message = Message(
        id=uuid.uuid4(),
        thread_id=thread.id,
        property_id=property_record.id,
        sender_actor_id=tenant.id,
        sent_at=now - timedelta(minutes=4),
        subject="Heating still broken",
        body="The heat has been off since yesterday and no one came.",
        thread_position=1,
    )
    case = Case(
        id=uuid.uuid4(),
        status=CaseStatus.IN_PROGRESS,
        priority=UrgencyLevel.HIGH,
        owner_actor_id=manager.id,
        primary_thread_id=thread.id,
        property_id=property_record.id,
        summary_text="Urgent heating outage",
        opened_at=now - timedelta(minutes=5),
    )
    assessment = Assessment(
        id=uuid.uuid4(),
        thread_id=thread.id,
        case_id=case.id,
        urgency_level=UrgencyLevel.HIGH,
        summary_text="Tenant reports heating outage and no-show appointment.",
        rationale_text="Potential habitability issue with prior missed action.",
        missing_information_json=["Confirmed contractor ETA"],
        contradictions_json=["Prior promise to attend yesterday was not fulfilled."],
        risk_tags_json=["habitability"],
        confidence_score=0.71,
        review_required=True,
    )
    action = RecommendedAction(
        id=uuid.uuid4(),
        assessment_id=assessment.id,
        case_id=case.id,
        action_text="Dispatch emergency HVAC contractor and confirm ETA to tenant.",
        suggested_owner="Property Manager",
        status=ActionStatus.PROPOSED,
    )
    evidence = AssessmentEvidence(
        id=uuid.uuid4(),
        assessment_id=assessment.id,
        message_id=message.id,
        snippet_text="The heat has been off since yesterday and no one came.",
    )
    document = Document(
        id=uuid.uuid4(),
        entity_type="thread",
        entity_id=thread.id,
        source_message_id=message.id,
        file_name="heating-photo.jpg",
        storage_path="/tmp/heating-photo.jpg",
        ingestion_status=IngestionStatus.COMPLETED,
    )
    audit_event = AuditEvent(
        id=uuid.uuid4(),
        aggregate_type=AggregateType.CASE,
        aggregate_id=str(case.id),
        event_type=EventType.STATUS_CHANGED,
        actor_identity="maeve.manager",
        payload_json={"detail": "Case moved to in_progress"},
    )

    db.add_all(
        [
            property_record,
            unit,
            lease,
            manager,
            tenant,
            thread,
            message,
            case,
            assessment,
            action,
            evidence,
            document,
            audit_event,
        ]
    )
    db.commit()
    return {"case_id": case.id, "message_id": message.id}


def test_case_workspace_timeline_and_context(client, workspace_data):
    case_id = workspace_data["case_id"]
    response = client.get(f"/api/v1/cases/{case_id}/workspace")
    assert response.status_code == 200
    payload = response.json()

    assert payload["header"]["case_id"] == str(case_id)
    assert payload["header"]["review_required"] is True
    assert payload["context"]["property_name"] == "Oak Court"
    assert len(payload["context"]["leases"]) == 1
    assert any(actor["display_name"] == "John Tenant" for actor in payload["context"]["actors"])
    assert any(doc["file_name"] == "heating-photo.jpg" for doc in payload["context"]["documents"])

    timeline = payload["timeline"]
    assert len(timeline) >= 4
    event_types = {event["event_type"] for event in timeline}
    assert "inbound_message" in event_types
    assert "triage_assessment" in event_types
    assert "recommended_action" in event_types
    assert "audit_event" in event_types

    occurred_at = [event["occurred_at"] for event in timeline]
    assert occurred_at == sorted(occurred_at)


def test_recommendation_event_exposes_evidence_reference(client, workspace_data):
    case_id = workspace_data["case_id"]
    message_id = workspace_data["message_id"]
    response = client.get(f"/api/v1/cases/{case_id}/workspace")
    assert response.status_code == 200
    payload = response.json()

    recommendation_events = [event for event in payload["timeline"] if event["event_type"] == "recommended_action"]
    assert len(recommendation_events) == 1
    evidence = recommendation_events[0]["evidence"]
    assert len(evidence) == 1
    assert evidence[0]["message_id"] == str(message_id)
    assert "heat has been off" in evidence[0]["snippet_text"]


def test_add_internal_note_and_action_record_to_timeline(client, workspace_data):
    case_id = workspace_data["case_id"]

    note_response = client.post(
        f"/api/v1/cases/{case_id}/timeline-events",
        json={
            "event_type": "internal_note",
            "actor_identity": "maeve.manager",
            "text": "Called vendor desk and requested immediate dispatch.",
            "metadata": {"channel": "phone"},
        },
    )
    assert note_response.status_code == 201
    note_event_id = note_response.json()["event_id"]

    action_response = client.post(
        f"/api/v1/cases/{case_id}/timeline-events",
        json={
            "event_type": "action_record",
            "actor_identity": "maeve.manager",
            "text": "Tenant notified with updated ETA.",
            "metadata": {"eta_minutes": 45},
        },
    )
    assert action_response.status_code == 201
    action_event_id = action_response.json()["event_id"]

    workspace_response = client.get(f"/api/v1/cases/{case_id}/workspace")
    assert workspace_response.status_code == 200
    payload = workspace_response.json()

    timeline_by_id = {event["event_id"]: event for event in payload["timeline"]}
    assert note_event_id in timeline_by_id
    assert action_event_id in timeline_by_id
    assert timeline_by_id[note_event_id]["event_type"] == "internal_note"
    assert timeline_by_id[action_event_id]["event_type"] == "action_record"
