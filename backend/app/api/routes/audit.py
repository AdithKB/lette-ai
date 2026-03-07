"""Audit log endpoint — in-memory store."""

from fastapi import APIRouter

from backend.app.schemas.workflow.triage import AuditLogEntry

router = APIRouter(prefix="/api", tags=["audit"])

AUDIT_LOG: list[AuditLogEntry] = []


@router.get("/audit-log", response_model=list[AuditLogEntry])
def get_audit_log() -> list[AuditLogEntry]:
    """Return the full audit log."""
    return AUDIT_LOG
