# Spec 01: Inbound Message Intake and Canonical Records

## Intent Summary
This specification defines how the PoC accepts inbound communication over HTTP, turns it into canonical message records, and preserves enough raw and normalized detail for every later triage, review, and audit workflow.

The product starts here. If intake is lossy, ambiguous, or inconsistent, every downstream classification and UI surface becomes unreliable. This spec therefore treats intake as a first-class product surface rather than a hidden transport concern.

## Problem Statement
Property managers receive messy inbound communication with inconsistent sender labels, payload structure, timestamps, attachments, and property references. The PoC is explicitly HTTP-only in its first phase, but it still needs a disciplined intake contract so the rest of the system can behave as if messages arrived from a dependable operational source.

Without a canonical intake layer, the system will drift into ad hoc parsing rules, duplicate message records, inconsistent audit history, and missing evidence for later explainability.

## Scope
### In Scope
1. Accept inbound communication through explicit HTTP endpoints only.
2. Preserve the raw inbound payload alongside normalized message fields.
3. Create canonical message records with stable identifiers.
4. Record the source channel label supplied by the caller, even though transport integration is out of scope.
5. Capture attachments and attachment metadata as linked intake artifacts.
6. Mark intake failures and partial-ingestion states visibly.
7. Expose intake status to downstream triage and review flows.

### Out of Scope
1. Direct integrations with email, SMS, portal, telephony, or PMS systems.
2. Production-grade authentication, anti-abuse controls, or tenant isolation.
3. Automated outbound communication.
4. OCR-heavy document extraction beyond storing attachment references for later use.

## Users and Actors
1. Property manager, who relies on every inbound item appearing once and only once in the system.
2. Operations owner, who may submit messages through a thin ingestion client or manual loader.
3. AI triage pipeline, which depends on canonical records rather than raw transport payloads.
4. Developer/operator, who needs visibility into malformed or duplicate intake attempts.

## Key Entities
1. Inbound submission: the HTTP request payload received by the system.
2. Canonical message: the normalized communication record used everywhere else in the product.
3. Message source label: the caller-supplied origin type such as `email`, `sms`, `portal`, `call_transcript`, or `manual`.
4. Attachment artifact: a file or file reference associated with a message.
5. Intake event: an auditable record of validation, acceptance, rejection, or partial completion.
6. Correlation key: an idempotency or upstream reference value used to prevent duplicate canonical records.

## Workflow Model
1. A caller submits one inbound message payload over HTTP.
2. The system validates the transport contract and rejects structurally invalid submissions before triage begins.
3. The system stores the raw payload as evidence for future replay and debugging.
4. The system normalizes core fields such as body text, timestamps, sender hints, source label, and attachment list.
5. The system assigns a canonical message identifier and persists the intake outcome.
6. The message enters a `received` state that can be consumed by thread assembly and triage.
7. If the submission is malformed but partially usable, the system records a visible `partial_intake` state rather than silently discarding fields.
8. If the submission is a duplicate according to correlation rules, the system records that outcome and links to the existing canonical message.

## State Model
1. `received`: payload accepted and canonical message created.
2. `partial_intake`: message created but one or more optional fields or attachments failed to normalize.
3. `rejected`: no canonical message created because required fields were invalid.
4. `duplicate`: request accepted as an audit event but mapped to an existing canonical message.
5. `quarantined`: payload retained for operator inspection because validation passed incompletely and automatic use would be unsafe.

## User Scenarios and Testing
### Primary Scenarios
1. An operations user posts a tenant complaint through an HTTP endpoint and sees it appear as one canonical message with the original body, source label, timestamp, and attachments preserved.
2. A caller retries the same submission after a timeout and the system links the retry to the existing canonical message rather than creating a second copy.
3. An inbound call transcript arrives without attachments but with low-quality metadata; the system accepts the message, records missing fields explicitly, and keeps the item visible for downstream review.
4. An invalid payload omits required message content; the system rejects it with a clear reason and leaves an intake audit event.

### Acceptance Scenarios
1. Given a structurally valid payload, when intake completes, then a canonical message record exists with a stable identifier and raw-payload reference.
2. Given a duplicate correlation key, when the request is retried, then the system does not create a second canonical message.
3. Given optional attachment processing failure, when the core message is otherwise valid, then the system marks the message `partial_intake` and preserves the failure reason.
4. Given a payload missing all usable message text, when submitted, then the system returns a rejection outcome and no triage workflow starts.

## Functional Requirements
| ID | Requirement | Status |
| --- | --- | --- |
| FR-001 | The system shall accept inbound communication through explicit HTTP endpoints only for the PoC. | Proposed |
| FR-002 | The system shall create one canonical message record for each accepted inbound submission. | Proposed |
| FR-003 | The system shall preserve the raw inbound payload alongside normalized fields for every accepted or quarantined submission. | Proposed |
| FR-004 | The system shall record source label, received timestamp, message body, sender hints, and attachment references as part of the canonical intake result. | Proposed |
| FR-005 | The system shall support caller-supplied correlation or idempotency keys to prevent duplicate canonical message creation. | Proposed |
| FR-006 | The system shall record an intake event for accepted, rejected, duplicate, partial, and quarantined outcomes. | Proposed |
| FR-007 | The system shall expose a machine-readable intake status so downstream thread and triage workflows can react to incomplete data. | Proposed |
| FR-008 | The system shall retain attachment metadata even when attachment content cannot yet be parsed or fully processed. | Proposed |
| FR-009 | The system shall surface rejection or quarantine reasons in a form visible to operators and developers. | Proposed |
| FR-010 | The system shall allow a canonical message to exist before sender, thread, or case resolution is complete. | Proposed |

## Non-Functional Requirements
| ID | Requirement | Status |
| --- | --- | --- |
| NFR-001 | Intake responses for structurally valid submissions shall complete within 2 seconds for payloads up to 1 MB, excluding downstream AI processing. | Proposed |
| NFR-002 | Canonical intake shall be idempotent for duplicate submissions using the same correlation key within a 30-day window. | Proposed |
| NFR-003 | The system shall preserve 100 percent of raw inbound payloads for accepted, quarantined, and rejected submissions unless the payload breaches explicit size constraints. | Proposed |
| NFR-004 | Intake outcome codes and reason strings shall be deterministic for equivalent invalid payloads across repeated test runs. | Proposed |
| NFR-005 | Intake audit history shall be queryable for the most recent 90 days in the PoC environment. | Proposed |

## Constraints
| ID | Constraint | Status |
| --- | --- | --- |
| C-001 | The first-phase product accepts communication over HTTP only and does not integrate directly with external communication systems. | Accepted |
| C-002 | The intake layer must preserve enough evidence for later explainability, review, and audit features. | Accepted |
| C-003 | Security hardening beyond a quality PoC baseline is out of scope for this specification. | Accepted |
| C-004 | Intake must tolerate incomplete upstream metadata because some submitters will not provide property, unit, or sender identifiers. | Accepted |
| C-005 | Canonical intake must not depend on thread, case, or actor resolution completing successfully in the same transaction. | Accepted |

## Edge Cases
1. A message body is present only as transcript fragments and includes speaker labels that later stages must interpret.
2. A submission includes attachments but no inline body text other than a short placeholder such as "see attached".
3. A client retries with the same correlation key but slightly different optional metadata.
4. A timestamp is missing or clearly invalid; intake must preserve the caller value while also recording server-received time.
5. A message arrives with sender hints that conflict with attachment filenames or transcript labels.

## Dependencies
1. Desired functionality baseline in `specs/desired-functionality.md`.
2. Shared domain vocabulary in the broader product specs set.
3. Later thread, case, and triage specs that consume canonical message records.

## Assumptions
1. The caller can provide at least one usable text field or transcript field for each accepted message.
2. Attachment binaries may be stored outside the core relational record as long as the canonical message retains a stable link.
3. Upstream callers can supply a best-effort source label even before direct integrations exist.

## Success Criteria
1. Every accepted inbound submission produces exactly one canonical message record or a visible duplicate mapping.
2. Operators can inspect raw payload, normalized fields, and intake outcome for any message shown in the triage product.
3. Integration tests can prove that malformed submissions fail visibly rather than disappearing silently.
4. Downstream specs can consume canonical messages without requiring transport-specific branching logic.
