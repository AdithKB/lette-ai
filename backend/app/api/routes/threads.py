import uuid
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.api.dependencies import get_repository
from backend.app.db.repositories.thread import ThreadRepository
from backend.app.schemas.api.thread import ThreadDetail, MessageRecord
from backend.app.schemas.api.case import AssessmentSummary

router = APIRouter(prefix="/v1/threads", tags=["threads"])

@router.get("/{thread_id}", response_model=ThreadDetail)
def get_thread_detail(
    thread_id: uuid.UUID,
    thread_repo: ThreadRepository = Depends(get_repository(ThreadRepository))
):
    thread = thread_repo.get_detail(thread_id)
    if not thread:
        raise HTTPException(status_code=404, detail="Thread not found")
        
    ordered_messages = sorted(thread.messages, key=lambda m: m.sent_at)
    messages = [
        MessageRecord(
            id=m.id,
            sent_at=m.sent_at,
            sender_display=(
                m.sender_actor.display_name
                if m.sender_actor and m.sender_actor.display_name
                else (
                    m.sender_actor.email
                    if m.sender_actor and m.sender_actor.email
                    else (
                        "Lette AI Agent"
                        if (m.sender_hints_json or {}).get("origin") == "agent_outreach"
                        else "unknown"
                    )
                )
            ),
            subject=m.subject,
            body=m.body,
            source_label=m.source_label,
            direction="outbound" if (m.sender_hints_json or {}).get("origin") == "agent_outreach" else "inbound",
            to_recipients=m.to_recipients_json or [],
            cc_recipients=m.cc_recipients_json or [],
        )
        for m in ordered_messages
    ]
    
    assessments = [
        AssessmentSummary(
            id=a.id,
            urgency=a.urgency_level,
            summary=a.summary_text or "",
            rationale=a.rationale_text or ""
        )
        for a in thread.assessments
    ]
    
    return ThreadDetail(
        id=thread.id,
        status=thread.current_status,
        summary=thread.summary_text,
        urgency=thread.urgency_level,
        messages=messages,
        assessments=assessments
    )
