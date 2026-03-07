from typing import Optional
from pydantic import BaseModel, Field

from backend.app.schemas.shared.common import BaseDomainModel


class PropertyBase(BaseModel):
    name: str
    external_id: Optional[str] = None
    property_type: Optional[str] = None
    manager_name: Optional[str] = None
    unit_count: Optional[int] = None
    metadata_json: Optional[dict] = Field(default_factory=dict)


class PropertyCreate(PropertyBase):
    pass


class PropertyUpdate(BaseModel):
    name: Optional[str] = None
    external_id: Optional[str] = None
    property_type: Optional[str] = None
    manager_name: Optional[str] = None
    unit_count: Optional[int] = None
    metadata_json: Optional[dict] = None


class Property(PropertyBase, BaseDomainModel):
    pass
