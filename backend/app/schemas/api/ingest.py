from pydantic import BaseModel
from typing import Optional

class DatasetImportRequest(BaseModel):
    source_path: str

class DatasetImportResponse(BaseModel):
    import_id: str
    status: str
