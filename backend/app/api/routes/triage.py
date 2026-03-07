import uuid
from fastapi import APIRouter, Depends, BackgroundTasks
from sqlalchemy.orm import Session
from backend.app.api.dependencies import get_db
from backend.app.schemas.api.triage import (
    MultiAgentOutreachRequest,
    MultiAgentOutreachResponse,
    TriageExecutionResponse,
)
from backend.app.workflows.triage import run_triage
from backend.app.workflows.multi_agent import run_multi_agent_outreach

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


@router.post("/{thread_id}/outreach", response_model=MultiAgentOutreachResponse)
def run_thread_outreach(
    thread_id: uuid.UUID,
    request: MultiAgentOutreachRequest,
    db: Session = Depends(get_db),
):
    final_state = run_multi_agent_outreach(
        thread_id=thread_id,
        auto_send=request.auto_send,
        max_recipients=request.max_recipients,
        user_request=request.user_request,
        selected_recipients=request.selected_recipients,
        metadata={"db": db},
    )
    sift_result = final_state.get("sift_result")
    outreach_result = final_state.get("outreach_result")
    return MultiAgentOutreachResponse(
        workflow_run_id=final_state["workflow_run_id"],
        status="completed" if not final_state.get("errors") else "failed",
        urgency=getattr(sift_result, "urgency", None),
        sift_summary=getattr(sift_result, "summary", None),
        drafts=getattr(outreach_result, "drafts", []),
        sent_messages=final_state.get("dispatch_results", []),
        errors=final_state.get("errors", []),
    )
