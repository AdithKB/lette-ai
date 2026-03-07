import uuid
from typing import Optional
from pydantic import BaseModel, EmailStr, Field

from backend.app.domain.enums import ActorType
from backend.app.schemas.shared.common import BaseDomainModel


class ActorBase(BaseModel):
    display_name: Optional[str] = None
    email: Optional[str] = None
    actor_type: ActorType = ActorType.UNKNOWN
    organization_name: Optional[str] = None
    role_title: Optional[str] = None
    property_id: Optional[uuid.UUID] = None
    unit_id: Optional[uuid.UUID] = None
    confidence_score: Optional[float] = None
    ambiguity_flag: bool = False
    metadata_json: Optional[dict] = Field(default_factory=dict)


class ActorCreate(ActorBase):
    pass


class ActorUpdate(BaseModel):
    display_name: Optional[str] = None
    email: Optional[str] = None
    actor_type: Optional[ActorType] = None
    organization_name: Optional[str] = None
    role_title: Optional[str] = None
    property_id: Optional[uuid.UUID] = None
    unit_id: Optional[uuid.UUID] = None
    confidence_score: Optional[float] = None
    ambiguity_flag: Optional[bool] = None
    metadata_json: Optional[dict] = None


class Actor(ActorBase, BaseDomainModel):
    pass
