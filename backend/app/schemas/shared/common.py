import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class TimestampSchema(BaseModel):
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class IDSchema(BaseModel):
    id: uuid.UUID

    model_config = ConfigDict(from_attributes=True)


class BaseDomainModel(IDSchema, TimestampSchema):
    pass
