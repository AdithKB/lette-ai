import json
import uuid

from backend.app.db.models.actor import Actor
from backend.app.db.models.actor_resolution import ActorResolutionDecision
from backend.app.db.models.message import Message
from backend.app.db.models.property import Property
from backend.app.db.models.unit import Unit
from backend.app.domain.enums import ActorResolutionSource, ActorResolutionStatus, ActorType
from backend.app.ingest.importer import import_dataset


def _write_dataset(path, *, property_external_id: str, email_payloads: list[dict]) -> str:
    payload = {
        "metadata": {
            "properties": [
                {
                    "id": property_external_id,
                    "name": f"Property {property_external_id}",
                    "type": "residential",
                    "manager": "Manager",
                    "units": 10,
                }
            ]
        },
        "emails": email_payloads,
    }
    file_path = path / f"{property_external_id}.json"
    file_path.write_text(json.dumps(payload), encoding="utf-8")
    return str(file_path)


def test_actor_resolution_high_confidence_with_evidence(db, tmp_path):
    prop = Property(id=uuid.uuid4(), external_id="prop_hi", name="High Confidence")
    db.add(prop)
    unit = Unit(id=uuid.uuid4(), property_id=prop.id, unit_label="4B")
    db.add(unit)
    actor = Actor(
        id=uuid.uuid4(),
        display_name="John Smith",
        email="john.smith@gmail.com",
        actor_type=ActorType.TENANT,
        property_id=prop.id,
        unit_id=unit.id,
    )
    db.add(actor)
    db.commit()

    dataset_path = _write_dataset(
        tmp_path,
        property_external_id="prop_hi",
        email_payloads=[
            {
                "id": "msg-hi-1",
                "thread_id": "thread-hi",
                "thread_position": 1,
                "timestamp": "2026-01-10T09:00:00Z",
                "from": {
                    "email": "john.smith@gmail.com",
                    "name": "John Smith",
                    "type": "tenant",
                    "property_id": "prop_hi",
                    "unit": "4B",
                },
                "to": "citynorth@manageco.ie",
                "subject": "Leak in unit 4B",
                "body": "Hello, this is John from unit 4B. Water leak in kitchen.",
                "attachments": [],
            }
        ],
    )

    import_dataset(dataset_path, db)

    message = db.query(Message).filter(Message.external_id == "msg-hi-1").first()
    decision = db.query(ActorResolutionDecision).filter(ActorResolutionDecision.message_id == message.id).first()

    assert message is not None
    assert decision is not None
    assert message.sender_actor_id == actor.id
    assert decision.status == ActorResolutionStatus.RESOLVED
    assert decision.resolved_actor_id == actor.id
    assert decision.evidence_json


def test_actor_resolution_ambiguous_conflict_requires_review(db, tmp_path):
    prop = Property(id=uuid.uuid4(), external_id="prop_amb", name="Ambiguous")
    db.add(prop)
    db.flush()
    db.add(
        Actor(
            id=uuid.uuid4(),
            display_name="Alex Tenant",
            email="shared@tenant.test",
            actor_type=ActorType.TENANT,
            property_id=prop.id,
        )
    )
    db.add(
        Actor(
            id=uuid.uuid4(),
            display_name="Jamie Tenant",
            email="shared@tenant.test",
            actor_type=ActorType.TENANT,
            property_id=prop.id,
        )
    )
    db.commit()

    dataset_path = _write_dataset(
        tmp_path,
        property_external_id="prop_amb",
        email_payloads=[
            {
                "id": "msg-amb-1",
                "thread_id": "thread-amb",
                "thread_position": 1,
                "timestamp": "2026-01-11T09:00:00Z",
                "from": {
                    "email": "shared@tenant.test",
                    "type": "tenant",
                    "property_id": "prop_amb",
                },
                "to": "citynorth@manageco.ie",
                "subject": "Question",
                "body": "Following up on my account.",
                "attachments": [],
            }
        ],
    )

    import_dataset(dataset_path, db)

    message = db.query(Message).filter(Message.external_id == "msg-amb-1").first()
    decision = db.query(ActorResolutionDecision).filter(ActorResolutionDecision.message_id == message.id).first()

    assert message is not None
    assert decision is not None
    assert message.sender_actor_id is None
    assert decision.status == ActorResolutionStatus.AMBIGUOUS
    assert decision.ambiguity_flag is True
    assert decision.requires_review is True


def test_actor_resolution_unknown_sender_kept_first_class(db, tmp_path):
    dataset_path = _write_dataset(
        tmp_path,
        property_external_id="prop_unknown",
        email_payloads=[
            {
                "id": "msg-unknown-1",
                "thread_id": "thread-unknown",
                "thread_position": 1,
                "timestamp": "2026-01-12T09:00:00Z",
                "from": {},
                "to": "citynorth@manageco.ie",
                "subject": "No metadata",
                "body": "Need help.",
                "attachments": [],
            }
        ],
    )

    import_dataset(dataset_path, db)

    message = db.query(Message).filter(Message.external_id == "msg-unknown-1").first()
    decision = db.query(ActorResolutionDecision).filter(ActorResolutionDecision.message_id == message.id).first()

    assert message is not None
    assert decision is not None
    assert message.sender_actor_id is None
    assert decision.status == ActorResolutionStatus.UNKNOWN
    assert decision.requires_review is True


def test_actor_resolution_reuses_manual_correction(client, db, tmp_path):
    prop = Property(id=uuid.uuid4(), external_id="prop_manual", name="Manual")
    db.add(prop)
    target_actor = Actor(
        id=uuid.uuid4(),
        display_name="Correct Person",
        email="manual@sender.test",
        actor_type=ActorType.TENANT,
        property_id=prop.id,
    )
    db.add(target_actor)
    db.commit()

    correction_response = client.post(
        "/api/v1/entities/resolution/corrections",
        json={
            "stable_sender_key": "email:manual@sender.test",
            "actor_id": str(target_actor.id),
            "actor_type": "tenant",
            "property_id": str(prop.id),
            "reason": "Reviewed and confirmed sender identity",
            "created_by": "reviewer@example.com",
        },
    )
    assert correction_response.status_code == 201

    dataset_path = _write_dataset(
        tmp_path,
        property_external_id="prop_manual",
        email_payloads=[
            {
                "id": "msg-manual-1",
                "thread_id": "thread-manual",
                "thread_position": 1,
                "timestamp": "2026-01-13T09:00:00Z",
                "from": {
                    "email": "manual@sender.test",
                    "name": "Some New Alias",
                    "type": "tenant",
                    "property_id": "prop_manual",
                },
                "to": "citynorth@manageco.ie",
                "subject": "Manual correction test",
                "body": "This sender should reuse the reviewer correction.",
                "attachments": [],
            }
        ],
    )

    import_dataset(dataset_path, db)

    message = db.query(Message).filter(Message.external_id == "msg-manual-1").first()
    decision = db.query(ActorResolutionDecision).filter(ActorResolutionDecision.message_id == message.id).first()

    assert message is not None
    assert decision is not None
    assert message.sender_actor_id == target_actor.id
    assert decision.status == ActorResolutionStatus.RESOLVED
    assert decision.resolution_source == ActorResolutionSource.MANUAL_CORRECTION
    assert decision.resolved_actor_id == target_actor.id
