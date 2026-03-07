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

# Pre-seeded triage summaries matching the frontend mock data.
# This gives the Q&A chain context about items already in the queue.
SEED_TRIAGE_CONTEXT: dict[str, list[str]] = {
    "Citynorth Quarter": [
        "- [CRITICAL] Eoin Byrne (tenant): Active water leak through bedroom ceiling from unit above — potential electrical hazard from water entering light fitting. | Apt 14B | Actions: 3 | Confidence: 0.96",
        "- [LOW] Tenant Apt 12C (tenant): Tenant asking for the building WiFi password. | Apt 12C | Mundane — auto-responded | Confidence: 0.95",
        "- [MEDIUM] Unknown Sender (unknown): Vague message with no clear intent — sender mentions 'my situation' without specifying a property, unit, or issue. | Actions: 2 | Confidence: 0.62",
    ],
    "Reds Works": [
        "- [CRITICAL] Emer Crowley (tenant): Heating failure for 3 days with no response to prior reports. Tenant has infant — threatens RTB complaint. | Apt 22A | Actions: 3 | Confidence: 0.94",
        "- [CRITICAL] Teresa Griffin (legal_regulator): Formal RTB dispute notification — tenant alleging 4-month unresolved damp/mould. Case Ref: DR-2026-0847. 28-day response deadline. | Apt 31C | Actions: 4 | Confidence: 0.98",
        "- [HIGH] Fergus Kelly (tenant): Tenant disputes proposed 10% rent increase, citing RPZ 2% cap. Requests correct renewal figure. | Apt 5F | Actions: 3 | Confidence: 0.91",
    ],
    "Graylings": [
        "- [HIGH] Mairead Coyne (contractor): Overdue invoice (19 days) for emergency lighting work. Contractor threatening to suspend future works across all properties. Invoice #4892 — 3,240 EUR + VAT. | Actions: 3 | Confidence: 0.93",
    ],
    "Ilah Residences": [
        "- [MEDIUM] Haruka Tanaka (tenant): Formal notice to vacate at lease end (April 30th). Tenant relocating to Amsterdam. Requests move-out inspection and deposit return details. Pre-existing bathroom tile crack noted on move-in report. | Apt 3D | Actions: 4 | Confidence: 0.82",
        "- [MEDIUM] Priya Kapoor (prospect): Corporate relocation inquiry for 4 units from TechCorp. High-value opportunity with corporate guarantee — ~96K EUR annual revenue. | Actions: 3 | Confidence: 0.91",
    ],
    "Thornbury Village": [
        "- [MEDIUM] Aidan Carroll (tenant): Direct debit for March rent failed due to bank account change (AIB to Revolut). Tenant proactively seeking resolution. | Apt 7A | Actions: 3 | Confidence: 0.78",
    ],
}


def format_triage_context(results: list[TriageResult], property_name: str) -> str:
    # Start with seed data for this property
    lines = list(SEED_TRIAGE_CONTEXT.get(property_name, []))

    # Add any live triage results
    relevant = [r for r in results if r.property_name and property_name in r.property_name]
    for r in relevant[:10]:
        lines.insert(0,
            f"- [{r.urgency.value.upper()}] {r.sender_name} ({r.sender_role.value}): "
            f"{r.topic_summary} | Actions: {len(r.recommended_actions)} | "
            f"Confidence: {r.overall_confidence:.2f}"
        )

    if not lines:
        return "No triage results for this property."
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
