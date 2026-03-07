import uuid
from typing import Any, Dict, List
from sqlalchemy import select
from sqlalchemy.orm import joinedload
from langchain_core.messages import HumanMessage, SystemMessage
from backend.app.db.session import SessionLocal
from backend.app.db.repositories.thread import ThreadRepository
from backend.app.db.models.thread import Thread
from backend.app.db.models.property import Property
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
    # Fetch thread with property for better grounding
    query = select(Thread).options(
        joinedload(Thread.messages),
        joinedload(Thread.property)
    ).where(Thread.id == thread_id)
    thread = db.scalars(query).unique().first()
    
    if not thread:
        return {"errors": [f"Thread {thread_id} not found"]}
        
    # Convert DB messages to LangChain messages
    sorted_messages = sorted(
        thread.messages, 
        key=lambda m: m.thread_position if m.thread_position is not None else 0
    )
    
    lc_messages = [
        HumanMessage(
            content=(
                f"Message ID: {m.id}\n"
                f"Subject: {m.subject}\n"
                f"From Actor ID: {m.sender_actor_id}\n"
                f"Body: {m.body}\n"
                f"Sent At: {m.sent_at}\n"
            ),
            additional_kwargs={"message_id": str(m.id)}
        )
        for m in sorted_messages
    ]
    
    context = {
        "external_thread_id": thread.external_thread_id,
        "current_status": thread.current_status,
        "urgency_level": thread.urgency_level,
    }
    
    if thread.property:
        # Fetch property units and leases for more context
        query_property = select(Property).options(
            joinedload(Property.units),
            joinedload(Property.leases)
        ).where(Property.id == thread.property.id)
        prop = db.scalars(query_property).unique().first()
        
        context["property"] = {
            "name": prop.name,
            "address": getattr(prop, "address", "N/A"), # address might be in metadata_json
            "property_type": prop.property_type,
            "units": [
                {"id": str(u.id), "unit_number": getattr(u, "unit_number", "N/A")}
                for u in prop.units
            ],
            "active_leases": [
                {
                    "id": str(l.id),
                    "unit_id": str(l.unit_id),
                    "status": l.status,
                    "start_date": str(l.start_date),
                    "end_date": str(l.end_date),
                    "terms": l.terms_json
                }
                for l in prop.leases if l.status == "active"
            ]
        }
    
    return {
        "messages": lc_messages,
        "context": context
    }

def assess_thread(state: TriageState) -> Dict[str, Any]:
    """
    Node to perform AI assessment using a structured model aligned with Spec 04.
    """
    model = get_model()
    structured_llm = model.with_structured_output(TriageOutputSchema)
    
    system_prompt = (
        "You are an AI property management assistant for Lette. "
        "Your goal is to interpret message and thread content into structured triage signals. "
        "The purpose is to make the next operational move obvious, explainable, and actionable.\n\n"
        "TASKS:\n"
        "1. Extract intent, topic (maintenance, payment, legal, inquiry, etc.), and operational fields (dates, unit, amounts, etc.).\n"
        "2. Score urgency (critical, high, medium, low) and risk (habitability, safety, legal, financial, reputational).\n"
        "3. Identify missing information that blocks confident action.\n"
        "4. Detect contradictions against known facts, thread history, or prior promises.\n"
        "5. Generate recommended next actions with suggested owner and due-target timeframe.\n"
        "6. Provide evidence snippets and confidence scores for your output.\n\n"
        "DECISION RULES:\n"
        "- Urgency and risk are separate dimensions.\n"
        "- Missing information is an actionable output, not just a failure.\n"
        "- Contradiction flags must point to the conflicting memory or record.\n"
        "- Maintenance issues with water, heat, or safety are CRITICAL urgency and carry habitability/safety risk.\n"
        "- Late payment inquiries or legal threats are HIGH urgency and carry financial/legal risk.\n"
        "- Set 'review_required' to true if confidence is below 0.7 or risk is high.\n\n"
        "Always provide evidence by referencing the specific message_id from the context."
    )
    
    messages = [SystemMessage(content=system_prompt)] + state["messages"]
    
    try:
        assessment = structured_llm.invoke(messages)
        return {"assessment": assessment}
    except Exception as e:
        return {"errors": [f"Model assessment failed: {str(e)}"]}
