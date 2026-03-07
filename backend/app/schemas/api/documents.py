import uuid
from typing import Optional
from pydantic import BaseModel

class DocumentDetail(BaseModel):
    id: uuid.UUID
    file_name: str
    mime_type: Optional[str] = None
    ingestion_status: str
    extracted_text: Optional[str] = None
