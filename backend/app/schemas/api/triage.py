from pydantic import BaseModel
from typing import Optional

class TriageExecutionResponse(BaseModel):
    workflow_run_id: str
    status: str
    trace_id: Optional[str] = None
