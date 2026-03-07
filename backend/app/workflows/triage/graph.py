import uuid
from typing import Dict, Any, Optional

from langgraph.graph import StateGraph, END
from backend.app.workflows.triage.state import TriageState
from backend.app.workflows.triage.nodes import load_context, assess_thread, update_memory
from backend.app.db.session import SessionLocal
from backend.app.db.repositories.assessment import AssessmentRepository
from backend.app.core.observability import get_langfuse_callback

def create_triage_graph():
    """Build the LangGraph for triage workflow."""
    workflow = StateGraph(TriageState)
    
    # Add Nodes
    workflow.add_node("load_context", load_context)
    workflow.add_node("assess_thread", assess_thread)
    workflow.add_node("update_memory", update_memory)
    
    # Define Edges
    workflow.set_entry_point("load_context")
    workflow.add_edge("load_context", "assess_thread")
    workflow.add_edge("assess_thread", "update_memory")
    workflow.add_edge("update_memory", END)
    
    return workflow.compile()

def run_triage(
    thread_id: uuid.UUID, 
    workflow_run_id: Optional[str] = None,
    metadata: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Entrypoint to run the triage workflow for a thread.
    Includes persistence and observability.
    """
    run_id = workflow_run_id or f"run_{uuid.uuid4().hex[:8]}"
    app = create_triage_graph()
    
    _metadata = metadata or {}
    
    initial_state = {
        "thread_id": thread_id,
        "workflow_run_id": run_id,
        "messages": [],
        "context": {},
        "assessment": None,
        "errors": [],
        "metadata": _metadata
    }
    
    # Instrumentation
    config = {"configurable": {"thread_id": str(thread_id)}}
    cb = get_langfuse_callback()
    if cb:
        config["callbacks"] = [cb]
    
    # Execute Graph
    print("DEBUG: Before app.invoke")
    final_state = app.invoke(initial_state, config=config)
    print("DEBUG: After app.invoke")
    
    # Persistence (Subtask T019)
    if final_state.get("assessment") and not final_state.get("errors"):
        print("DEBUG: Getting DB and saving assessment")
        db = _metadata.get("db")
        if db:
            repo = AssessmentRepository(db)
            repo.save_assessment_result(
                thread_id=thread_id,
                workflow_run_id=run_id,
                result=final_state["assessment"]
            )
        else:
            with SessionLocal() as db:
                repo = AssessmentRepository(db)
                repo.save_assessment_result(
                    thread_id=thread_id,
                    workflow_run_id=run_id,
                    result=final_state["assessment"]
                )
            
    return final_state
