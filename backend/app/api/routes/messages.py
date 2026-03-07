"""Message processing and triage endpoint."""

import uuid
from datetime import datetime, timezone

from fastapi import APIRouter

from backend.app.api.routes.config import AUTONOMY_THRESHOLD
from backend.app.api.routes.audit import AUDIT_LOG
from backend.app.schemas.workflow.triage import (
    AuditLogEntry,
    AnswerResult,
    AnswerSource,
    ProcessMessageRequest,
    ProcessMessageResponse,
    TriageResult,
)
from backend.app.workflows.triage.chain import run_triage
from backend.app.workflows.triage.classifier import classify_message
from backend.app.workflows.triage.qa_chain import run_qa
from backend.app.workflows.triage.knowledge_base import format_kb_context, PROPERTY_NAMES

router = APIRouter(prefix="/api/messages", tags=["messages"])

# Live triage results stored for Q&A context
TRIAGE_RESULTS: list[TriageResult] = []


def format_triage_context(results: list[TriageResult], property_name: str) -> str:
    relevant = [r for r in results if r.property_name and property_name in r.property_name]
    if not relevant:
        return "No triage results yet for this property."
    lines = []
    for r in relevant[:10]:
        lines.append(
            f"- [{r.urgency.value.upper()}] {r.sender_name} ({r.sender_role.value}): "
            f"{r.topic_summary} | Actions: {len(r.recommended_actions)} | "
            f"Confidence: {r.overall_confidence:.2f}"
        )
    return "\n".join(lines)


def format_audit_context(audit_log: list[AuditLogEntry]) -> str:
    if not audit_log:
        return "No audit log entries yet."
    lines = []
    for e in audit_log[:10]:
        lines.append(
            f"- [{e.urgency_level.upper()}] {e.message_summary} | "
            f"Routing: {e.routing_decision} | Confidence: {e.confidence_score:.2f}"
        )
    return "\n".join(lines)


@router.post("/process", response_model=ProcessMessageResponse)
async def process_message(request: ProcessMessageRequest) -> ProcessMessageResponse:
    """Triage an inbound message or answer a manager question using the AI chain."""
    # 1. Classify the message
    classification = await classify_message(request.message)

    if classification.mode == "question":
        # --- Q&A branch ---
        property_name = PROPERTY_NAMES.get(request.property_id, request.property_id)
        kb_context = format_kb_context(request.property_id)
        triage_context = format_triage_context(TRIAGE_RESULTS, property_name)
        audit_context = format_audit_context(AUDIT_LOG)

        qa_result = await run_qa(
            question=request.message,
            kb_context=kb_context,
            triage_context=triage_context,
            audit_context=audit_context,
        )

        answer_result = AnswerResult(
            answer=qa_result.answer,
            sources=[
                AnswerSource(type=s.get("type", "unknown"), summary=s.get("summary", ""))
                for s in qa_result.sources
            ],
            suggested_followups=qa_result.suggested_followups,
            property_name=property_name,
        )

        return ProcessMessageResponse(mode="question", answer=answer_result)

    # --- Triage branch (default) ---
    # 2. Fetch knowledge base context for the property
    kb_context = format_kb_context(request.property_id)

    # 3. Invoke the LangChain chain
    result = await run_triage(message=request.message, kb_context=kb_context)

    # 4. Determine routing decision based on autonomy threshold
    threshold = AUTONOMY_THRESHOLD["value"]
    routing_decision = (
        "AUTO_TRIAGED"
        if result.overall_confidence >= threshold
        else "HUMAN_REVIEW_REQUIRED"
    )

    # 5. Create audit log entry
    audit_entry = AuditLogEntry(
        id=f"audit-{uuid.uuid4().hex[:8]}",
        thread_id=f"thread-{uuid.uuid4().hex[:8]}",
        timestamp_utc=datetime.now(timezone.utc).isoformat(),
        message_summary=result.topic_summary,
        sender_role=result.sender_role.value,
        intent=result.intent.value,
        urgency_level=result.urgency.value,
        risk_tags=[tag.value for tag in result.risk_tags],
        confidence_score=result.overall_confidence,
        autonomy_threshold_at_decision=threshold,
        routing_decision=routing_decision,
        recommended_action=(
            result.recommended_actions[0].action
            if result.recommended_actions
            else "No action recommended"
        ),
        human_override=None,
        final_action_taken=(
            result.recommended_actions[0].action
            if routing_decision == "AUTO_TRIAGED" and result.recommended_actions
            else None
        ),
        manager_id=None if routing_decision == "AUTO_TRIAGED" else "sarah.brennan",
    )
    AUDIT_LOG.append(audit_entry)

    # 6. Store triage result for Q&A context
    TRIAGE_RESULTS.append(result)

    return ProcessMessageResponse(mode="triage", triage=result)
