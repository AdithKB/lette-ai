from typing import Annotated, Any, Dict, List, Optional
from uuid import UUID

from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages
from typing_extensions import TypedDict

from backend.app.schemas.workflow.multi_agent import (
    DataSifterOutput,
    DispatchRecord,
    OutreachAgentOutput,
)


class MultiAgentState(TypedDict):
    thread_id: UUID
    workflow_run_id: str
    auto_send: bool
    max_recipients: int
    user_request: Optional[str]
    selected_recipients: List[str]
    messages: Annotated[List[BaseMessage], add_messages]
    thread_context: Dict[str, Any]
    sift_result: Optional[DataSifterOutput]
    outreach_result: Optional[OutreachAgentOutput]
    dispatch_results: List[DispatchRecord]
    errors: List[str]
    metadata: Dict[str, Any]
