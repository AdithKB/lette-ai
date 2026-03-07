from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from sqlalchemy.orm import Session

from backend.app.db.models.audit_event import AuditEvent
from backend.app.db.models.document import Document
from backend.app.db.models.intake_event import IntakeEvent
from backend.app.db.models.message import Message
from backend.app.db.models.thread import Thread
from backend.app.db.repositories.intake_event import IntakeEventRepository
from backend.app.domain.enums import AggregateType, EventType, IngestionStatus, IntakeStatus
from backend.app.schemas.api.ingest import InboundAttachment, InboundMessageIntakeResponse, InboundMessageRequest


class InboundMessageIntakeService:
    def __init__(self, db: Session):
        self.db = db
        self.intake_event_repo = IntakeEventRepository(db)

    def intake(self, request: InboundMessageRequest) -> InboundMessageIntakeResponse:
        raw_payload = request.model_dump(mode="json")
        server_received_at = datetime.now(timezone.utc)

        duplicate_response = self._handle_duplicate_if_present(request, raw_payload)
        if duplicate_response is not None:
            return duplicate_response

        normalized_body = self._normalize_body(request)
        if not normalized_body:
            event = self._create_intake_event(
                status=IntakeStatus.REJECTED,
                source_label=request.source_label.value,
                correlation_key=request.correlation_key,
                reason_code="missing_message_content",
                reason_detail="No usable body, transcript_text, or transcript_fragments were provided.",
                raw_payload_json=raw_payload,
                normalized_payload_json={},
            )
            self._create_audit_event(
                aggregate_type=AggregateType.MESSAGE,
                aggregate_id=str(event.id),
                event_type=EventType.STATUS_CHANGED,
                payload_json={"intake_status": IntakeStatus.REJECTED.value, "reason_code": "missing_message_content"},
            )
            self.db.commit()
            return InboundMessageIntakeResponse(
                intake_event_id=event.id,
                intake_status=IntakeStatus.REJECTED,
                reason_code="missing_message_content",
                reason_detail=event.reason_detail,
            )

        thread = self._resolve_or_create_thread(request)

        attachment_metadata, attachment_failures = self._normalize_attachments(request.attachments)
        intake_status = IntakeStatus.RECEIVED
        reason_code: str | None = None
        reason_detail: str | None = None

        if request.force_quarantine:
            intake_status = IntakeStatus.QUARANTINED
            reason_code = "forced_quarantine"
            reason_detail = "Submission was explicitly marked for quarantine by the caller."
        elif attachment_failures:
            intake_status = IntakeStatus.PARTIAL_INTAKE
            reason_code = "invalid_attachment_metadata"
            reason_detail = "; ".join(attachment_failures)

        message = Message(
            external_id=request.upstream_message_id,
            thread_id=thread.id,
            body=normalized_body,
            sent_at=request.caller_received_at or server_received_at,
            to_recipients_json=request.to_recipients,
            cc_recipients_json=request.cc_recipients,
            subject=request.subject,
            attachments_json=attachment_metadata,
            source_label=request.source_label.value,
            correlation_key=request.correlation_key,
            intake_status=intake_status.value,
            intake_reasons_json=[reason_code] if reason_code else [],
            sender_hints_json=request.sender_hints.model_dump(mode="json"),
            caller_received_at_raw=request.caller_received_at_raw,
            server_received_at=server_received_at,
            raw_payload_json=raw_payload,
        )
        self.db.add(message)
        self.db.flush()

        for doc in self._build_documents(message.id, attachment_metadata):
            self.db.add(doc)

        event = self._create_intake_event(
            status=intake_status,
            source_label=request.source_label.value,
            correlation_key=request.correlation_key,
            canonical_message_id=message.id,
            reason_code=reason_code,
            reason_detail=reason_detail,
            raw_payload_json=raw_payload,
            normalized_payload_json={
                "body": normalized_body,
                "subject": request.subject,
                "source_label": request.source_label.value,
                "attachment_count": len(attachment_metadata),
            },
        )

        self._create_audit_event(
            aggregate_type=AggregateType.MESSAGE,
            aggregate_id=str(message.id),
            event_type=EventType.CREATED,
            payload_json={
                "intake_status": intake_status.value,
                "intake_event_id": str(event.id),
                "correlation_key": request.correlation_key,
            },
        )

        self.db.commit()

        return InboundMessageIntakeResponse(
            intake_event_id=event.id,
            intake_status=intake_status,
            canonical_message_id=message.id,
            thread_id=thread.id,
            reason_code=reason_code,
            reason_detail=reason_detail,
        )

    def _handle_duplicate_if_present(
        self,
        request: InboundMessageRequest,
        raw_payload_json: dict[str, Any],
    ) -> InboundMessageIntakeResponse | None:
        if not request.correlation_key:
            return None

        existing = self.intake_event_repo.get_recent_by_correlation_key(request.correlation_key, window_days=30)
        if existing is None:
            return None

        mapped_message_id = existing.canonical_message_id or existing.duplicate_of_message_id
        duplicate_event = self._create_intake_event(
            status=IntakeStatus.DUPLICATE,
            source_label=request.source_label.value,
            correlation_key=request.correlation_key,
            canonical_message_id=mapped_message_id,
            duplicate_of_message_id=mapped_message_id,
            reason_code="duplicate_correlation_key",
            reason_detail="Correlation key matched an existing intake event in the idempotency window.",
            raw_payload_json=raw_payload_json,
            normalized_payload_json={},
        )
        self._create_audit_event(
            aggregate_type=AggregateType.MESSAGE,
            aggregate_id=str(mapped_message_id) if mapped_message_id else str(duplicate_event.id),
            event_type=EventType.STATUS_CHANGED,
            payload_json={
                "intake_status": IntakeStatus.DUPLICATE.value,
                "intake_event_id": str(duplicate_event.id),
                "correlation_key": request.correlation_key,
            },
        )
        self.db.commit()

        return InboundMessageIntakeResponse(
            intake_event_id=duplicate_event.id,
            intake_status=IntakeStatus.DUPLICATE,
            canonical_message_id=mapped_message_id,
            duplicate_of_message_id=mapped_message_id,
            reason_code="duplicate_correlation_key",
            reason_detail=duplicate_event.reason_detail,
        )

    def _resolve_or_create_thread(self, request: InboundMessageRequest) -> Thread:
        if request.upstream_thread_id:
            existing_thread = (
                self.db.query(Thread)
                .filter(Thread.external_thread_id == request.upstream_thread_id)
                .first()
            )
            if existing_thread is not None:
                return existing_thread

        thread = Thread(external_thread_id=request.upstream_thread_id)
        self.db.add(thread)
        self.db.flush()
        return thread

    @staticmethod
    def _normalize_body(request: InboundMessageRequest) -> str:
        if request.body:
            return request.body
        if request.transcript_text:
            return request.transcript_text
        fragments = [
            f"{fragment.speaker_label or 'speaker'}: {fragment.text.strip()}"
            for fragment in request.transcript_fragments
            if fragment.text.strip()
        ]
        return "\n".join(fragments)

    @staticmethod
    def _normalize_attachments(attachments: list[InboundAttachment]) -> tuple[list[dict[str, Any]], list[str]]:
        normalized: list[dict[str, Any]] = []
        failures: list[str] = []

        for index, attachment in enumerate(attachments, start=1):
            has_reference = bool(attachment.storage_path or attachment.external_url)
            if not attachment.file_name and not has_reference:
                failures.append(f"attachment_{index}: missing file_name and reference")
                continue

            file_name = attachment.file_name or f"attachment-{index}"
            normalized.append(
                {
                    "file_name": file_name,
                    "mime_type": attachment.mime_type,
                    "storage_path": attachment.storage_path,
                    "external_url": attachment.external_url,
                    "metadata": attachment.metadata,
                }
            )

        return normalized, failures

    @staticmethod
    def _build_documents(message_id, attachment_metadata: list[dict[str, Any]]) -> list[Document]:
        documents: list[Document] = []
        for attachment in attachment_metadata:
            storage_path = attachment.get("storage_path") or attachment.get("external_url")
            if not storage_path:
                continue

            documents.append(
                Document(
                    entity_type="message",
                    entity_id=message_id,
                    source_message_id=message_id,
                    file_name=attachment["file_name"],
                    mime_type=attachment.get("mime_type"),
                    storage_path=storage_path,
                    ingestion_status=IngestionStatus.PENDING,
                )
            )
        return documents

    def _create_intake_event(
        self,
        *,
        status: IntakeStatus,
        source_label: str,
        correlation_key: str | None,
        raw_payload_json: dict[str, Any],
        normalized_payload_json: dict[str, Any],
        canonical_message_id=None,
        duplicate_of_message_id=None,
        reason_code: str | None = None,
        reason_detail: str | None = None,
    ) -> IntakeEvent:
        event = IntakeEvent(
            status=status.value,
            source_label=source_label,
            reason_code=reason_code,
            reason_detail=reason_detail,
            correlation_key=correlation_key,
            canonical_message_id=canonical_message_id,
            duplicate_of_message_id=duplicate_of_message_id,
            raw_payload_json=raw_payload_json,
            normalized_payload_json=normalized_payload_json,
        )
        self.db.add(event)
        self.db.flush()
        return event

    def _create_audit_event(
        self,
        *,
        aggregate_type: AggregateType,
        aggregate_id: str,
        event_type: EventType,
        payload_json: dict[str, Any],
    ) -> None:
        self.db.add(
            AuditEvent(
                aggregate_type=aggregate_type,
                aggregate_id=aggregate_id,
                event_type=event_type,
                payload_json=payload_json,
            )
        )
