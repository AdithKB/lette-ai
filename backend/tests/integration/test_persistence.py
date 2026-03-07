import uuid
import pytest
from sqlalchemy.orm import Session

from backend.app.db.models.property import Property
from backend.app.db.models.actor import Actor
from backend.app.db.repositories.property import PropertyRepository
from backend.app.db.repositories.actor import ActorRepository
from backend.app.domain.enums import ActorType


def test_property_repository_create(db: Session):
    repo = PropertyRepository(db)
    prop = repo.create(obj_in={
        "name": "Test Property",
        "external_id": "EXT-001",
        "property_type": "residential"
    })
    
    assert prop.id is not None
    assert prop.name == "Test Property"
    
    fetched = repo.get_by_external_id("EXT-001")
    assert fetched is not None
    assert fetched.id == prop.id


def test_actor_repository_create_with_property(db: Session):
    prop_repo = PropertyRepository(db)
    actor_repo = ActorRepository(db)
    
    prop = prop_repo.create(obj_in={"name": "Actor Property"})
    
    actor = actor_repo.create(obj_in={
        "display_name": "John Doe",
        "email": "john@example.com",
        "actor_type": ActorType.TENANT,
        "property_id": prop.id
    })
    
    assert actor.id is not None
    assert actor.property_id == prop.id
    
    fetched = actor_repo.get_by_email("john@example.com")
    assert fetched is not None
    assert fetched.display_name == "John Doe"
    assert fetched.property_id == prop.id
