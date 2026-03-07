"""Message processing and triage endpoint."""

import uuid
from datetime import datetime, timezone

from fastapi import APIRouter

from backend.app.api.routes.config import AUTONOMY_THRESHOLD
from backend.app.api.routes.audit import AUDIT_LOG
from backend.app.schemas.workflow.triage import (
    AuditLogEntry,
    ProcessMessageRequest,
    TriageResult,
)
from backend.app.workflows.triage.chain import run_triage
from backend.app.workflows.triage.knowledge_base import format_kb_context

router = APIRouter(prefix="/api/messages", tags=["messages"])


@router.post("/process", response_model=TriageResult)
async def process_message(request: ProcessMessageRequest) -> TriageResult:
    """Triage an inbound message using the AI chain."""
    # 1. Fetch knowledge base context for the property
    kb_context = format_kb_context(request.property_id)

    # 2. Invoke the LangChain chain
    result = await run_triage(message=request.message, kb_context=kb_context)

    # 3. Determine routing decision based on autonomy threshold
    threshold = AUTONOMY_THRESHOLD["value"]
    routing_decision = (
        "AUTO_TRIAGED"
        if result.overall_confidence >= threshold
        else "HUMAN_REVIEW_REQUIRED"
    )

    # 4. Create audit log entry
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

    return result
