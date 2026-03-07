from typing import Annotated, List, Dict, Any, Optional
from typing_extensions import TypedDict
from uuid import UUID

from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages

from backend.app.schemas.workflow.triage import TriageOutputSchema

class TriageState(TypedDict):
    # Core identification
    thread_id: UUID
    workflow_run_id: str
    
    # Message history for the LLM
    messages: Annotated[List[BaseMessage], add_messages]
    
    # Enrichment data (Thread, Case, Property, Lease details)
    context: Dict[str, Any]
    
    # The final result of triage
    assessment: Optional[TriageOutputSchema]
    
    # Observability and error handling
    errors: List[str]
    metadata: Dict[str, Any]
