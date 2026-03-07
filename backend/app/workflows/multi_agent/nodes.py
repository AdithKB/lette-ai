from datetime import datetime, timezone
from typing import Any, Dict, List

from langchain_core.messages import HumanMessage, SystemMessage
from sqlalchemy import select
from sqlalchemy.orm import joinedload

from backend.app.db.models.actor import Actor
from backend.app.db.models.message import Message
from backend.app.db.models.thread import Thread
from backend.app.db.session import SessionLocal
from backend.app.domain.enums import ActorType, MessageSourceLabel, IntakeStatus
from backend.app.schemas.workflow.multi_agent import (
    DataSifterOutput,
    DispatchRecord,
    OutreachAgentOutput,
)
from backend.app.workflows.multi_agent.state import MultiAgentState
from backend.app.workflows.triage.modeling import get_model


def load_thread_context(state: MultiAgentState) -> Dict[str, Any]:
    thread_id = state["thread_id"]
    db = state.get("metadata", {}).get("db")
    if db:
        return _load_thread_context_with_db(db, thread_id)
    with SessionLocal() as session:
        return _load_thread_context_with_db(session, thread_id)


def _load_thread_context_with_db(db, thread_id) -> Dict[str, Any]:
    query = (
        select(Thread)
        .options(joinedload(Thread.messages).joinedload(Message.sender_actor), joinedload(Thread.property))
        .where(Thread.id == thread_id)
    )
    thread = db.scalars(query).unique().first()
    if thread is None:
        return {"errors": [f"Thread {thread_id} not found"]}

    contractors: List[Actor] = []
    if thread.property_id is not None:
        contractors = list(
            db.scalars(
                select(Actor)
                .where(
                    Actor.property_id == thread.property_id,
                    Actor.actor_type == ActorType.CONTRACTOR,
                )
                .order_by(Actor.display_name.asc())
            ).all()
        )

    sorted_messages = sorted(thread.messages, key=lambda row: row.sent_at)
    lc_messages = [
        HumanMessage(
            content=(
                f"Message ID: {msg.id}\n"
                f"Sender: {msg.sender_actor.display_name if msg.sender_actor else 'unknown'}\n"
                f"Subject: {msg.subject}\n"
                f"Body: {msg.body}\n"
            )
        )
        for msg in sorted_messages
    ]

    context = {
        "thread_summary": thread.summary_text,
        "property_name": thread.property.name if thread.property else None,
        "contractors": [
            {
                "actor_id": str(actor.id),
                "display_name": actor.display_name or actor.email or "Unknown",
                "email": actor.email,
            }
            for actor in contractors
        ],
    }
    return {"messages": lc_messages, "thread_context": context}


def data_sifter_agent(state: MultiAgentState) -> Dict[str, Any]:
    model = get_model()
    structured = model.with_structured_output(DataSifterOutput)
    prompt = SystemMessage(
        content=(
            "You are the Data Sifter agent. "
            "Review the thread and identify actionable outreach opportunities "
            "to potential clients or contractors. Return strict structured output.\n"
            "If the issue is maintenance/repairs (for example broken tap, leak, heating fault), "
            "you should usually set needs_outreach=true and include a contractor outreach finding."
        )
    )
    messages = [prompt] + state["messages"]
    try:
        result = structured.invoke(messages)
        return {"sift_result": result}
    except Exception as exc:  # pragma: no cover - defensive
        return {"errors": [f"Data sifter failed: {exc}"]}


def outreach_agent(state: MultiAgentState) -> Dict[str, Any]:
    sift_result = state.get("sift_result")
    if not sift_result or not sift_result.findings or not sift_result.needs_outreach:
        return {
            "outreach_result": OutreachAgentOutput(
                manager_note="No outreach needed based on sifted findings.",
                drafts=[],
            )
        }

    model = get_model()
    structured = model.with_structured_output(OutreachAgentOutput)
    findings_payload = [
        f"- recipient={item.recipient}, target_type={item.target_type}, rationale={item.rationale}"
        for item in sift_result.findings[: state["max_recipients"]]
    ]
    thread_context = state.get("thread_context", {})
    user_request = state.get("user_request")
    user_instruction_block = (
        f"\nManager request to honor:\n{user_request.strip()}\n"
        if user_request and user_request.strip()
        else ""
    )
    prompt = SystemMessage(
        content=(
            "You are the Outreach agent. Draft concise, professional outreach messages.\n"
            "Drafts should be practical and tied to the finding rationale.\n"
            f"Thread summary: {thread_context.get('thread_summary')}\n"
            f"Property: {thread_context.get('property_name')}\n"
            f"Findings:\n{chr(10).join(findings_payload)}"
            f"{user_instruction_block}"
        )
    )
    try:
        result = structured.invoke([prompt])
        limited = result.model_copy(
            update={"drafts": result.drafts[: state["max_recipients"]]}
        )
        return {"outreach_result": limited}
    except Exception as exc:  # pragma: no cover - defensive
        return {"errors": [f"Outreach agent failed: {exc}"]}


def dispatch_messages(state: MultiAgentState) -> Dict[str, Any]:
    outreach = state.get("outreach_result")
    if outreach is None or not outreach.drafts:
        return {"dispatch_results": []}
    if not state["auto_send"]:
        return {"dispatch_results": []}

    selected_recipients = set(state.get("selected_recipients", []))
    drafts_to_send = [
        draft
        for draft in outreach.drafts
        if not selected_recipients or draft.recipient in selected_recipients
    ]
    db = state.get("metadata", {}).get("db")
    now = datetime.now(timezone.utc)
    dispatched = [
        DispatchRecord(
            recipient=draft.recipient,
            channel=draft.channel,
            status="sent",
            sent_at=now,
            subject=draft.subject,
        )
        for draft in drafts_to_send
    ]
    if db is not None and drafts_to_send:
        thread = db.get(Thread, state["thread_id"])
        max_position = (
            db.scalar(
                select(Message.thread_position)
                .where(Message.thread_id == state["thread_id"])
                .order_by(Message.thread_position.desc())
                .limit(1)
            )
            or 0
        )
        for idx, draft in enumerate(drafts_to_send, start=1):
            outbound_message = Message(
                thread_id=state["thread_id"],
                property_id=thread.property_id if thread else None,
                thread_position=max_position + idx,
                sent_at=now,
                sender_actor_id=None,
                to_recipients_json=[draft.recipient],
                cc_recipients_json=[],
                subject=draft.subject,
                body=draft.body,
                source_label=MessageSourceLabel.MANUAL.value,
                intake_status=IntakeStatus.RECEIVED.value,
                sender_hints_json={
                    "origin": "agent_outreach",
                    "channel": draft.channel,
                    "target_type": draft.target_type,
                },
                raw_payload_json={
                    "workflow_run_id": state["workflow_run_id"],
                    "auto_send": state["auto_send"],
                },
            )
            db.add(outbound_message)
            db.flush()
            dispatched[idx - 1].message_id = outbound_message.id
        if thread is not None:
            thread.latest_message_at = now
        db.commit()
    return {"dispatch_results": dispatched}
