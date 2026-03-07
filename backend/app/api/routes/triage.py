import uuid
from fastapi import APIRouter, Depends, BackgroundTasks
from backend.app.schemas.api.triage import TriageExecutionResponse
from backend.app.workflows.triage import run_triage

router = APIRouter(prefix="/v1/threads", tags=["triage"])

@router.post("/{thread_id}/triage", response_model=TriageExecutionResponse, status_code=202)
def run_thread_triage(
    thread_id: uuid.UUID,
    background_tasks: BackgroundTasks
):
    workflow_run_id = f"run_{uuid.uuid4().hex[:8]}"
    
    # Run triage in background
    background_tasks.add_task(run_triage, thread_id, workflow_run_id)
    
    return TriageExecutionResponse(
        workflow_run_id=workflow_run_id,
        status="accepted"
    )
