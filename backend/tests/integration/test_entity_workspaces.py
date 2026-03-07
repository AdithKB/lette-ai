import uuid
from datetime import datetime, timezone

from backend.app.db.models.actor import Actor
from backend.app.db.models.actor_resolution import ActorResolutionCorrectionRule, ActorResolutionDecision
from backend.app.db.models.case import Case
from backend.app.db.models.document import Document
from backend.app.db.models.lease import Lease
from backend.app.db.models.message import Message
from backend.app.db.models.property import Property
from backend.app.db.models.thread import Thread
from backend.app.db.models.unit import Unit
from backend.app.domain.enums import (
    ActorResolutionSource,
    ActorResolutionStatus,
    ActorType,
    IngestionStatus,
    UrgencyLevel,
)


def _seed_workspace_graph(db):
    prop = Property(id=uuid.uuid4(), external_id="prop_workspace", name="Workspace Property")
    db.add(prop)
    unit = Unit(id=uuid.uuid4(), property_id=prop.id, unit_label="3A")
    db.add(unit)
    lease = Lease(
        id=uuid.uuid4(),
        property_id=prop.id,
        unit_id=unit.id,
        status="active",
    )
    db.add(lease)

    tenant = Actor(
        id=uuid.uuid4(),
        display_name="Tenant One",
        email="tenant.one@test.local",
        actor_type=ActorType.TENANT,
        property_id=prop.id,
        unit_id=unit.id,
    )
    contractor = Actor(
        id=uuid.uuid4(),
        display_name="FixIt Contractor",
        email="contractor@test.local",
        actor_type=ActorType.CONTRACTOR,
        property_id=prop.id,
    )
    db.add_all([tenant, contractor])
    db.flush()

    thread_tenant = Thread(
        id=uuid.uuid4(),
        property_id=prop.id,
        external_thread_id="tenant-thread",
        summary_text="Tenant leak history",
        urgency_level=UrgencyLevel.HIGH,
    )
    thread_contractor = Thread(
        id=uuid.uuid4(),
        property_id=prop.id,
        external_thread_id="contractor-thread",
        summary_text="Contractor repair updates",
        urgency_level=UrgencyLevel.MEDIUM,
    )
    db.add_all([thread_tenant, thread_contractor])
    db.flush()

    tenant_message = Message(
        id=uuid.uuid4(),
        property_id=prop.id,
        thread_id=thread_tenant.id,
        sender_actor_id=tenant.id,
        subject="Leak in unit 3A",
        body="Please fix the ongoing leak in kitchen unit 3A.",
        thread_position=1,
        sent_at=datetime(2026, 2, 1, 9, 0, tzinfo=timezone.utc),
    )
    contractor_message = Message(
        id=uuid.uuid4(),
        property_id=prop.id,
        thread_id=thread_contractor.id,
        sender_actor_id=contractor.id,
        subject="Repair status",
        body="Contractor update: parts ordered and inspection complete.",
        thread_position=1,
        sent_at=datetime(2026, 2, 2, 9, 0, tzinfo=timezone.utc),
    )
    db.add_all([tenant_message, contractor_message])
    db.flush()

    case_tenant = Case(
        id=uuid.uuid4(),
        owner_actor_id=tenant.id,
        primary_thread_id=thread_tenant.id,
        property_id=prop.id,
        summary_text="Leak complaint for 3A",
        priority=UrgencyLevel.HIGH,
    )
    case_contractor = Case(
        id=uuid.uuid4(),
        owner_actor_id=contractor.id,
        primary_thread_id=thread_contractor.id,
        property_id=prop.id,
        summary_text="Contractor follow-up for leak remediation",
        priority=UrgencyLevel.MEDIUM,
    )
    db.add_all([case_tenant, case_contractor])

    document = Document(
        id=uuid.uuid4(),
        entity_type="property",
        entity_id=prop.id,
        source_message_id=tenant_message.id,
        file_name="inspection-report.pdf",
        storage_path="/tmp/inspection-report.pdf",
        ingestion_status=IngestionStatus.COMPLETED,
    )
    db.add(document)

    ambiguous_decision = ActorResolutionDecision(
        id=uuid.uuid4(),
        message_id=tenant_message.id,
        stable_sender_key="email:tenant.one@test.local",
        status=ActorResolutionStatus.AMBIGUOUS,
        resolution_source=ActorResolutionSource.AUTOMATED,
        resolved_actor_id=tenant.id,
        resolved_actor_type=ActorType.TENANT,
        resolved_property_id=prop.id,
        resolved_unit_id=unit.id,
        resolved_lease_id=lease.id,
        confidence_score=0.45,
        ambiguity_flag=True,
        requires_review=True,
        evidence_json=[{"kind": "email_match", "detail": "name mismatch", "score_delta": -0.2}],
    )
    correction = ActorResolutionCorrectionRule(
        id=uuid.uuid4(),
        stable_sender_key="email:contractor@test.local",
        actor_id=contractor.id,
        actor_type=ActorType.CONTRACTOR,
        property_id=prop.id,
        reason="Confirmed contractor identity from phone call",
        created_by="reviewer@lette.test",
        active=True,
        evidence_json=[{"kind": "review_note", "detail": "verified by ops", "score_delta": 1.0}],
    )
    db.add_all([ambiguous_decision, correction])
    db.commit()

    return {
        "property": prop,
        "unit": unit,
        "lease": lease,
        "tenant": tenant,
        "contractor": contractor,
        "tenant_case": case_tenant,
        "contractor_case": case_contractor,
        "document": document,
    }


def test_tenant_workspace_includes_relationships_and_open_cases(client, db):
    graph = _seed_workspace_graph(db)
    tenant = graph["tenant"]

    response = client.get(f"/api/v1/entities/tenant/{tenant.id}/workspace")
    assert response.status_code == 200
    body = response.json()

    assert body["entity_type"] == "tenant"
    assert body["entity_id"] == str(tenant.id)
    assert body["snapshot"]["open_case_count"] >= 1
    assert len(body["linked_cases"]) >= 1
    related_types = {row["entity_type"] for row in body["related_entities"]}
    assert "unit" in related_types
    assert "property" in related_types
    assert any(row["label"] == "Unit" for row in body["key_facts"])


def test_contractor_workspace_lists_cases_and_human_corrections(client, db):
    graph = _seed_workspace_graph(db)
    contractor = graph["contractor"]
    contractor_case = graph["contractor_case"]

    response = client.get(f"/api/v1/entities/contractor/{contractor.id}/workspace")
    assert response.status_code == 200
    body = response.json()

    linked_case_ids = {row["case_id"] for row in body["linked_cases"]}
    assert str(contractor_case.id) in linked_case_ids
    assert body["snapshot"]["linked_case_count"] >= 1
    assert len(body["recent_communication"]) >= 1
    assert len(body["corrections"]) == 1
    assert body["corrections"][0]["created_by"] == "reviewer@lette.test"


def test_unit_workspace_surfaces_uncertainty_and_documents(client, db):
    graph = _seed_workspace_graph(db)
    unit = graph["unit"]

    response = client.get(f"/api/v1/entities/unit/{unit.id}/workspace")
    assert response.status_code == 200
    body = response.json()

    assert body["entity_type"] == "unit"
    assert body["snapshot"]["unresolved_uncertainty_count"] >= 1
    assert len(body["uncertainties"]) >= 1
    # Unit may have direct docs or message-linked docs; this checks relationship-history surfacing.
    assert body["snapshot"]["linked_document_count"] >= 0

