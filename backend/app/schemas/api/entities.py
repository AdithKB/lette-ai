import uuid
from typing import Optional
from pydantic import BaseModel

class EntityDetail(BaseModel):
    id: uuid.UUID
    entity_type: str
    display_name: str
    history_summary: Optional[str] = None
