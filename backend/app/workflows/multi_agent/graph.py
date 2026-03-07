import uuid
from typing import Any, Dict, Optional

from langgraph.graph import END, StateGraph

from backend.app.workflows.multi_agent.nodes import (
    data_sifter_agent,
    dispatch_messages,
    load_thread_context,
    outreach_agent,
)
from backend.app.workflows.multi_agent.state import MultiAgentState


def create_multi_agent_graph():
    workflow = StateGraph(MultiAgentState)
    workflow.add_node("load_thread_context", load_thread_context)
    workflow.add_node("data_sifter_agent", data_sifter_agent)
    workflow.add_node("outreach_agent", outreach_agent)
    workflow.add_node("dispatch_messages", dispatch_messages)

    workflow.set_entry_point("load_thread_context")
    workflow.add_edge("load_thread_context", "data_sifter_agent")
    workflow.add_edge("data_sifter_agent", "outreach_agent")
    workflow.add_edge("outreach_agent", "dispatch_messages")
    workflow.add_edge("dispatch_messages", END)
    return workflow.compile()


def run_multi_agent_outreach(
    thread_id: uuid.UUID,
    *,
    auto_send: bool = False,
    max_recipients: int = 3,
    user_request: Optional[str] = None,
    selected_recipients: Optional[list[str]] = None,
    workflow_run_id: Optional[str] = None,
    metadata: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    app = create_multi_agent_graph()
    initial_state: MultiAgentState = {
        "thread_id": thread_id,
        "workflow_run_id": workflow_run_id or f"multi_{uuid.uuid4().hex[:8]}",
        "auto_send": auto_send,
        "max_recipients": max_recipients,
        "user_request": user_request,
        "selected_recipients": selected_recipients or [],
        "messages": [],
        "thread_context": {},
        "sift_result": None,
        "outreach_result": None,
        "dispatch_results": [],
        "errors": [],
        "metadata": metadata or {},
    }
    return app.invoke(initial_state)
