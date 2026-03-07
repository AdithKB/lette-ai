import uuid
from typing import Any, Dict, List

from langchain_core.messages import HumanMessage, SystemMessage
from backend.app.db.session import SessionLocal
from backend.app.db.repositories.thread import ThreadRepository
from backend.app.workflows.triage.state import TriageState
from backend.app.workflows.triage.modeling import get_model
from backend.app.schemas.workflow.triage import TriageOutputSchema

def load_context(state: TriageState) -> Dict[str, Any]:
    """
    Node to load thread context and messages from the database.
    """
    thread_id = state["thread_id"]
    db = state.get("metadata", {}).get("db")
    
    # Use provided DB session if available (for testing), else use SessionLocal
    if db:
        return _load_context_with_db(db, thread_id)
    
    with SessionLocal() as db:
        return _load_context_with_db(db, thread_id)

def _load_context_with_db(db, thread_id) -> Dict[str, Any]:
    thread_repo = ThreadRepository(db)
    thread = thread_repo.get_with_messages(thread_id)
    
    if not thread:
        return {"errors": [f"Thread {thread_id} not found"]}
        
    # Convert DB messages to LangChain messages
    # Sort messages by thread position or sent_at
    sorted_messages = sorted(
        thread.messages, 
        key=lambda m: m.thread_position if m.thread_position is not None else 0
    )
    
    lc_messages = [
        HumanMessage(
            content=f"Subject: {m.subject}\nFrom Actor: {m.sender_actor_id}\nBody: {m.body}",
            additional_kwargs={"message_id": str(m.id)}
        )
        for m in sorted_messages
    ]
    
    return {
        "messages": lc_messages,
        "context": {
            "external_thread_id": thread.external_thread_id,
            "current_status": thread.current_status,
            "urgency_level": thread.urgency_level,
        }
    }

def assess_thread(state: TriageState) -> Dict[str, Any]:
    """
    Node to perform AI assessment using a structured model.
    """
    model = get_model()
    structured_llm = model.with_structured_output(TriageOutputSchema)
    
    system_prompt = (
        "You are an AI property management assistant for Lette.\n\n"
        "Your task is to triage an incoming email thread and output a comprehensive assessment.\n"
        "Follow these rules strictly:\n\n"
        "1. IDENTIFY SENDER & TOPIC: Understand who is writing (tenant, landlord, contractor) and what the core issue is.\n"
        "2. EXTRACT ENTITIES: Find dates, unit numbers, names, and monetary amounts.\n"
        "3. DETERMINE URGENCY: Score as critical, high, medium, or low. Water/heat failure is CRITICAL. Late payments are HIGH.\n"
        "4. TAG RISKS: Apply tags if applicable (habitability, safety, legal, financial, reputational).\n"
        "5. MISSING INFORMATION: Detect gaps that materially block taking a recommended action. If key details like unit number, access times, or invoice copies are missing, output them as specific missing_information strings.\n"
        "6. CONTRADICTIONS: Look for things the sender says that conflict with established context (e.g. 'I didn't hear back' vs thread history). List them in the contradictions field.\n"
        "7. RECOMMENDATIONS: Propose specific, operational next actions. Assign an owner (e.g. 'Maintenance Team', 'Property Manager').\n\n"
        "Always provide evidence snippets by referencing the exact text and standardise rationale."
    )
    
    messages = [SystemMessage(content=system_prompt)] + state["messages"]
    
    try:
        assessment = structured_llm.invoke(messages)
        return {"assessment": assessment}
    except Exception as e:
        return {"errors": [f"Model assessment failed: {str(e)}"]}
