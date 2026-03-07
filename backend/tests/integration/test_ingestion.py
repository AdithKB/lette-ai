import pytest
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from backend.app.db.models.property import Property
from backend.app.db.models.actor import Actor
from backend.app.db.models.thread import Thread
from backend.app.db.models.message import Message
from backend.app.db.models.unit import Unit


def test_ingestion_totals(db: Session):
    # Dataset has 100 emails
    message_count = db.scalar(select(func.count(Message.id)))
    assert message_count > 0
    print(f"Total messages ingested: {message_count}")
    
    property_count = db.scalar(select(func.count(Property.id)))
    assert property_count > 0
    print(f"Total properties ingested: {property_count}")
    
    actor_count = db.scalar(select(func.count(Actor.id)))
    assert actor_count > 0
    print(f"Total actors ingested: {actor_count}")


def test_property_unit_actor_resolution(db: Session):
    # Check if we have actors linked to units and properties
    stmt = select(Actor).where(Actor.unit_id != None)
    actors_with_units = db.scalars(stmt).all()
    assert len(actors_with_units) > 0
    
    for actor in actors_with_units:
        assert actor.property_id is not None
        assert actor.unit is not None
        assert actor.property is not None
        assert actor.unit.property_id == actor.property_id


def test_thread_message_linking(db: Session):
    # Check if threads have messages
    stmt = select(Thread)
    threads = db.scalars(stmt).all()
    assert len(threads) > 0
    
    for thread in threads:
        assert len(thread.messages) > 0
        for msg in thread.messages:
            assert msg.thread_id == thread.id
