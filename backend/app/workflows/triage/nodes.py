import uuid
from typing import Any, Dict, List
from sqlalchemy import select
from sqlalchemy.orm import joinedload
from sqlalchemy.orm.attributes import flag_modified
from datetime import datetime, timezone
from langchain_core.messages import HumanMessage, SystemMessage
from backend.app.db.session import SessionLocal
from backend.app.db.repositories.thread import ThreadRepository
from backend.app.db.models.thread import Thread
from backend.app.db.models.message import Message
from backend.app.db.models.actor import Actor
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
    # Fetch thread with property and messages (joined with sender actor)
    query = select(Thread).options(
        joinedload(Thread.messages).joinedload(Message.sender_actor),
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
    
    # Identify sender and fetch memory
    sender_memory = {}
    if sorted_messages:
        # Get the sender of the most recent message to represent the "current" actor context
        last_message = sorted_messages[-1]
        if last_message.sender_actor:
            sender_memory = last_message.sender_actor.memory_json or {}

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
        "sender_memory": sender_memory,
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
                {"id": str(u.id), "unit_label": u.unit_label}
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
        "1. IDENTIFY SENDER & TOPIC: Understand who is writing (tenant, landlord, contractor) and classify the core issue.\n"
        "2. EXTRACT ENTITIES: Find dates, unit numbers, names, monetary amounts, and other operational fields.\n"
        "3. SCORE URGENCY: critical, high, medium, or low. Urgency and risk are separate dimensions.\n"
        "4. TAG RISKS: Apply tags from: habitability, safety, legal, financial, reputational.\n"
        "5. MISSING INFORMATION: Detect gaps that materially block confident action (unit number, access times, invoice copies, etc.).\n"
        "6. CONTRADICTIONS: Detect statements that conflict with known facts, thread history, or prior promises. Point to the conflicting record.\n"
        "7. RECOMMENDATIONS: Propose specific, operational next actions with suggested owner and due-target timeframe.\n"
        "8. EVIDENCE & CONFIDENCE: Provide evidence snippets referencing the specific message_id and a confidence score.\n\n"
        "DECISION RULES:\n"
        "- Maintenance issues with water, heat, or safety are CRITICAL urgency and carry habitability/safety risk.\n"
        "- Late payment inquiries or legal threats are HIGH urgency and carry financial/legal risk.\n"
        "- Missing information is an actionable output, not just a failure mode.\n"
        "- Set 'review_required' to true if confidence is below 0.7 or risk is high.\n\n"
        "Always provide evidence by referencing the specific message_id from the context."
    )
    
    messages = [SystemMessage(content=system_prompt)] + state["messages"]
    
    # Inject sender memory into first message if available
    if state["context"].get("sender_memory"):
        memory_str = "\n".join([f"- {k}: {v}" for k, v in state["context"]["sender_memory"].items()])
        memory_msg = SystemMessage(content=f"PAST USER MEMORY (RELEVANT FACTS FROM PREVIOUS INTERACTIONS):\n{memory_str}")
        # Insert after system prompt but before messages
        messages.insert(1, memory_msg)

    try:
        assessment = structured_llm.invoke(messages)
        return {"assessment": assessment}
    except Exception as e:
        return {"errors": [f"Model assessment failed: {str(e)}"]}

def update_memory(state: TriageState) -> Dict[str, Any]:
    """
    Node to update the sender's memory based on the triage assessment.
    """
    assessment = state.get("assessment")
    if not assessment:
        return {}
    
    thread_id = state["thread_id"]
    db = state.get("metadata", {}).get("db")
    
    # Internal function to update memory in DB
    def _update(db_session):
        # Find the last message's actor
        msg_query = select(Message).where(Message.thread_id == thread_id).order_by(Message.sent_at.desc()).limit(1)
        last_msg = db_session.scalars(msg_query).first()
        if not last_msg or not last_msg.sender_actor_id:
            return
            
        actor = db_session.get(Actor, last_msg.sender_actor_id)
        if not actor:
            return
            
        current_memory = actor.memory_json or {}
        
        # Simple heuristic: store extracted entities and summary as memory
        # In a real app, this would be more selective or LLM-driven
        new_facts = {
            "last_topic": assessment.topic,
            "last_summary": assessment.summary,
            "updated_at": datetime.now(timezone.utc).isoformat()
        }
        
        # Merge extracted entities into memory
        if assessment.extracted_entities:
            for k, v in assessment.extracted_entities.items():
                if v:
                    current_memory[f"fact_{k}"] = v
                
        current_memory.update(new_facts)
        actor.memory_json = current_memory
        flag_modified(actor, "memory_json")
        db_session.add(actor)
        db_session.commit()

    if db:
        _update(db)
    else:
        with SessionLocal() as db_session:
            _update(db_session)
            
    return {}
