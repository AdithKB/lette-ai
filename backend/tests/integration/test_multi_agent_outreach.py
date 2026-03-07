import uuid
from unittest.mock import MagicMock, patch
from sqlalchemy import select

from backend.app.db.models.actor import Actor
from backend.app.db.models.message import Message
from backend.app.db.models.property import Property
from backend.app.db.models.thread import Thread
from backend.app.domain.enums import ActorType, UrgencyLevel
from backend.app.schemas.workflow.multi_agent import (
    DataSifterFinding,
    DataSifterOutput,
    OutreachAgentOutput,
    OutreachDraft,
)


def _seed_thread(db):
    property_entity = Property(id=uuid.uuid4(), name="Outreach Property", external_id="prop-outreach")
    db.add(property_entity)
    contractor = Actor(
        id=uuid.uuid4(),
        display_name="Rapid Repairs Ltd",
        email="rapid.repairs@example.com",
        actor_type=ActorType.CONTRACTOR,
        property_id=property_entity.id,
    )
    db.add(contractor)
    thread = Thread(
        id=uuid.uuid4(),
        external_thread_id="thread-outreach",
        property_id=property_entity.id,
        summary_text="Leak needing contractor follow-up",
    )
    db.add(thread)
    db.flush()
    db.add(
        Message(
            id=uuid.uuid4(),
            thread_id=thread.id,
            property_id=property_entity.id,
            sender_actor_id=contractor.id,
            subject="Leak follow-up",
            body="We can attend tomorrow morning for inspection.",
            thread_position=1,
        )
    )
    db.commit()
    return thread, contractor


def test_outreach_endpoint_returns_drafts_without_sending(client, db):
    thread, contractor = _seed_thread(db)
    sift = DataSifterOutput(
        summary="Potential contractor outreach detected.",
        urgency=UrgencyLevel.HIGH,
        needs_outreach=True,
        findings=[
            DataSifterFinding(
                target_type="contractor",
                actor_id=contractor.id,
                recipient=contractor.email,
                rationale="Contractor offered next-day visit; confirm slot.",
                confidence=0.9,
            )
        ],
    )
    outreach = OutreachAgentOutput(
        manager_note="One contractor message should be sent for confirmation.",
        drafts=[
            OutreachDraft(
                target_type="contractor",
                recipient=contractor.email,
                subject="Confirm tomorrow visit",
                body="Please confirm attendance window for tomorrow morning.",
                channel="email",
                send_now=True,
            )
        ],
    )

    mock_model = MagicMock()
    mock_structured = MagicMock()
    mock_structured.invoke.side_effect = [sift, outreach]
    mock_model.with_structured_output.return_value = mock_structured

    with patch("backend.app.workflows.multi_agent.nodes.get_model", return_value=mock_model):
        response = client.post(
            f"/api/v1/threads/{thread.id}/outreach",
            json={
                "auto_send": False,
                "max_recipients": 3,
                "user_request": "Use a friendly tone and ask for a 2-hour ETA window.",
            },
        )

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "completed"
    assert payload["urgency"] == "high"
    assert payload["sift_summary"] == "Potential contractor outreach detected."
    assert len(payload["drafts"]) == 1
    assert payload["drafts"][0]["recipient"] == contractor.email
    assert payload["sent_messages"] == []


def test_outreach_endpoint_sends_when_auto_send_enabled(client, db):
    thread, contractor = _seed_thread(db)
    sift = DataSifterOutput(
        summary="Outreach required.",
        urgency=UrgencyLevel.MEDIUM,
        needs_outreach=True,
        findings=[
            DataSifterFinding(
                target_type="contractor",
                actor_id=contractor.id,
                recipient=contractor.email,
                rationale="Schedule coordination required.",
                confidence=0.8,
            )
        ],
    )
    outreach = OutreachAgentOutput(
        manager_note="Dispatch this message now.",
        drafts=[
            OutreachDraft(
                target_type="contractor",
                recipient=contractor.email,
                subject="Schedule confirmation",
                body="Please confirm exact arrival time.",
                channel="email",
                send_now=True,
            )
        ],
    )

    mock_model = MagicMock()
    mock_structured = MagicMock()
    mock_structured.invoke.side_effect = [sift, outreach]
    mock_model.with_structured_output.return_value = mock_structured

    with patch("backend.app.workflows.multi_agent.nodes.get_model", return_value=mock_model):
        response = client.post(
            f"/api/v1/threads/{thread.id}/outreach",
            json={"auto_send": True, "max_recipients": 3},
        )

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "completed"
    assert len(payload["sent_messages"]) == 1
    assert payload["sent_messages"][0]["recipient"] == contractor.email
    assert payload["sent_messages"][0]["status"] == "sent"
    assert payload["sent_messages"][0]["message_id"] is not None
    persisted = db.scalars(
        select(Message).where(Message.thread_id == thread.id, Message.subject == "Schedule confirmation")
    ).first()
    assert persisted is not None
    assert persisted.to_recipients_json == [contractor.email]
    assert (persisted.sender_hints_json or {}).get("origin") == "agent_outreach"


def test_outreach_endpoint_sends_only_selected_recipients(client, db):
    thread, _ = _seed_thread(db)
    recipient_one = "team.one@example.com"
    recipient_two = "team.two@example.com"
    sift = DataSifterOutput(
        summary="Multiple recipients need follow up.",
        urgency=UrgencyLevel.MEDIUM,
        needs_outreach=True,
        findings=[
            DataSifterFinding(
                target_type="contractor",
                actor_id=None,
                recipient=recipient_one,
                rationale="Primary contractor availability confirmation.",
                confidence=0.9,
            ),
            DataSifterFinding(
                target_type="contractor",
                actor_id=None,
                recipient=recipient_two,
                rationale="Backup contractor check.",
                confidence=0.75,
            ),
        ],
    )
    outreach = OutreachAgentOutput(
        manager_note="Drafted outreach for both vendors.",
        drafts=[
            OutreachDraft(
                target_type="contractor",
                recipient=recipient_one,
                subject="Primary slot confirmation",
                body="Please confirm tomorrow morning availability.",
                channel="email",
                send_now=True,
            ),
            OutreachDraft(
                target_type="contractor",
                recipient=recipient_two,
                subject="Backup slot confirmation",
                body="Please confirm if you can cover tomorrow morning.",
                channel="email",
                send_now=True,
            ),
        ],
    )

    mock_model = MagicMock()
    mock_structured = MagicMock()
    mock_structured.invoke.side_effect = [sift, outreach]
    mock_model.with_structured_output.return_value = mock_structured

    with patch("backend.app.workflows.multi_agent.nodes.get_model", return_value=mock_model):
        response = client.post(
            f"/api/v1/threads/{thread.id}/outreach",
            json={
                "auto_send": True,
                "max_recipients": 3,
                "selected_recipients": [recipient_two],
            },
        )

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "completed"
    assert len(payload["drafts"]) == 2
    assert len(payload["sent_messages"]) == 1
    assert payload["sent_messages"][0]["recipient"] == recipient_two
    persisted = db.scalars(
        select(Message).where(Message.thread_id == thread.id, Message.subject == "Backup slot confirmation")
    ).first()
    assert persisted is not None
    not_sent = db.scalars(
        select(Message).where(Message.thread_id == thread.id, Message.subject == "Primary slot confirmation")
    ).first()
    assert not_sent is None
