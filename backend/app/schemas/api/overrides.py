import uuid
from datetime import datetime
from typing import Dict, Any
from pydantic import BaseModel

class OverrideCreateRequest(BaseModel):
    target_type: str
    target_id: uuid.UUID
    editor_identity: str
    reason: str
    override_payload: Dict[str, Any]

class OverrideRecord(BaseModel):
    id: uuid.UUID
    target_type: str
    target_id: uuid.UUID
    editor_identity: str
    reason: str
    created_at: datetime
