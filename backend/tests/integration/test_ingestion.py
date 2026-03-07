import pytest
import os
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from backend.app.db.models.property import Property
from backend.app.db.models.actor import Actor
from backend.app.db.models.thread import Thread
from backend.app.db.models.message import Message
from backend.app.db.models.unit import Unit

@pytest.fixture(scope="module")
def ingested_data(engine):
    # We need a separate session for ingestion to avoid transaction conflicts with tests
    session_factory = sessionmaker(bind=engine)
    db = session_factory()
    from backend.app.ingest.importer import import_dataset
    
    # Use the test data file
    file_path = "proptech-test-data.json"
    if not os.path.exists(file_path):
        # Try relative to project root if running from elsewhere
        file_path = "../../proptech-test-data.json"
        
    import_dataset(file_path, db)
    db.commit()
    db.close()
    yield
    # Cleanup if needed? Usually tables fixture handles it.

from sqlalchemy.orm import sessionmaker

def test_ingestion_api(client):
    # Test triggering ingestion via API
    # (We use a non-existent path to test error handling first)
    response = client.post("/api/v1/ingest/dataset", json={"source_path": "non-existent.json"})
    assert response.status_code == 404
    
    # Test valid path (since it's backgrounded, we just check acceptance)
    response = client.post("/api/v1/ingest/dataset", json={"source_path": "proptech-test-data.json"})
    assert response.status_code == 202
    assert response.json()["status"] == "accepted"

def test_ingestion_totals(db: Session, ingested_data):
    # Dataset has 100 emails
    message_count = db.scalar(select(func.count(Message.id)))
    assert message_count > 0
    
    property_count = db.scalar(select(func.count(Property.id)))
    assert property_count > 0
    
    actor_count = db.scalar(select(func.count(Actor.id)))
    assert actor_count > 0

def test_property_unit_actor_resolution(db: Session, ingested_data):
    # Check if we have actors linked to units and properties
    stmt = select(Actor).where(Actor.unit_id != None)
    actors_with_units = db.scalars(stmt).all()
    assert len(actors_with_units) > 0
    
    for actor in actors_with_units:
        assert actor.property_id is not None
        assert actor.unit is not None
        assert actor.property is not None
        # Check reverse relationship
        assert actor in actor.unit.actors
