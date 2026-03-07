# Feature Specification: Lette AI Communication Triage Core

**Feature**: `001-lette-ai-inbox-triage-mvp`  
**Mission**: `software-dev`  
**Status**: `Draft`  
**Created**: `2026-03-07`  
**Source Data Reference**: `proptech-test-data.json` (100 email records, thread-based history, sender metadata)

## Intent Summary

Build a basic Lette AI feature that helps property managers process high-volume, unstructured communication by:

1. Identifying who each message is from.
2. Understanding context across message threads.
3. Assessing urgency.
4. Surfacing clear recommended next actions.

The feature should let a manager quickly understand what matters most and what they should do next.

## Problem Statement

Property managers receive mixed inbound communication from tenants, landlords, contractors, prospects, internal staff, legal contacts, and automated alerts. Messages vary in format, urgency, and completeness, and related context is often spread across multiple thread entries. Without structured triage, urgent issues can be delayed and non-urgent work can consume attention.

## Goals

1. Reduce time needed to understand incoming communication priority.
2. Improve consistency of urgency assessment.
3. Make next-step decisions explicit and auditable.
4. Preserve human control for final operational decisions.

## Scope

### In Scope

1. Message-level sender identification and confidence.
2. Thread-level context assembly and concise summary.
3. Urgency classification into `critical`, `high`, `medium`, `low`.
4. Recommended next actions with suggested owner and target response window.
5. Prioritized triage queue with filtering and status tracking.
6. Human override of AI outputs.

### Out of Scope (This Basic Feature)

1. Autonomous outbound communication.
2. Full property management workflow execution (leasing/accounting/maintenance systems of record).
3. Multi-channel ingestion beyond the provided email-like structure.

## Assumptions

1. Initial ingestion uses the JSON message shape represented in `proptech-test-data.json`.
2. The system may encounter sender types beyond the documented list and must classify unknowns safely.
3. Human review is required before any external operational action is executed.
4. Property-level context is available via `property_id` and dataset metadata for v1.
5. Constitution context is currently unavailable (`.kittify/constitution/constitution.md` missing), so governance defaults are applied.

## User Scenarios & Testing

### Primary Scenario 1: Emergency Maintenance Triage

A tenant reports an active leak with possible electrical risk.  
Expected result: the thread is prioritized near the top, marked `critical` or `high` with safety rationale, and includes immediate recommended actions (for example emergency contractor dispatch and tenant safety follow-up).

Acceptance checks:

1. Sender is identified as tenant with confidence score.
2. Thread context includes related replies in chronological order.
3. Urgency is high enough to place the item in top-priority queue segment.
4. Recommended actions include at least one immediate action and one follow-up action.

### Primary Scenario 2: Legal/Compliance Notification

A legal sender provides a dispute or compliance notice.  
Expected result: item is tagged legal risk, prioritized appropriately, and action recommendation includes escalation path.

Acceptance checks:

1. Sender is identified as legal or flagged ambiguous for review.
2. Risk rationale references legal/compliance indicators in message content.
3. Recommendation includes escalation owner and due-time target.

### Primary Scenario 3: Prospect Inquiry

A prospect asks about availability or viewing.  
Expected result: message is treated as non-emergency, routed to follow-up workflow, and not mixed with critical operational incidents.

Acceptance checks:

1. Sender is identified as prospect (or unknown with confidence warning).
2. Urgency defaults to medium/low unless explicit deadline language exists.
3. Recommended next action reflects response workflow, not emergency dispatch.

### Primary Scenario 4: Thread Continuity

Multiple messages in one thread come from different parties over time.  
Expected result: manager sees one thread summary with latest state and unresolved next step.

Acceptance checks:

1. Messages are grouped by `thread_id`.
2. Summary includes latest known status and unresolved commitments.
3. Recommendations update when new thread messages arrive.

### Edge Cases

1. Missing sender name or unrecognized email domain.
2. Conflicting urgency cues across thread messages.
3. Empty subject with meaningful body text.
4. Multiple possible intents in one message (for example payment + maintenance).
5. System-generated alerts without direct human sender.

## Functional Requirements

| ID | Requirement | Acceptance Criteria | Status |
| --- | --- | --- | --- |
| FR-001 | The system must ingest each inbound message record with core fields (message ID, thread ID, timestamp, sender block, subject, body, attachments, read status). | For every ingested record, all provided source fields are visible in the triage detail view without silent dropping. | Proposed |
| FR-002 | The system must identify likely sender role for each message and provide a confidence value. | Every message shows one of: known role, unknown role, or ambiguous role plus a non-empty confidence indicator. | Proposed |
| FR-003 | The system must group messages into threads and present chronological context. | Messages sharing the same thread ID appear in one thread view ordered by timestamp and thread position. | Proposed |
| FR-004 | The system must produce a concise thread summary focused on latest state and unresolved needs. | Each active thread displays a summary that mentions current issue state and at least one unresolved item when applicable. | Proposed |
| FR-005 | The system must assign urgency level (`critical`, `high`, `medium`, `low`) per thread with rationale evidence. | Every thread has exactly one urgency level and a rationale referencing message content snippets. | Proposed |
| FR-006 | The system must generate at least one recommended next action per active thread. | Each non-resolved thread shows one or more actions containing action text, suggested owner, and response window target. | Proposed |
| FR-007 | The system must provide a prioritized queue ordered by urgency then oldest unresolved timestamp. | Queue ordering consistently places higher urgency items first; ties are broken by oldest unresolved item first. | Proposed |
| FR-008 | The system must support queue filters by property, sender role, urgency, and thread status. | Users can apply each filter independently and in combination, and results update accordingly. | Proposed |
| FR-009 | The system must allow managers to override sender, urgency, and recommended actions. | User edits are saved and visible in thread history with editor identity and timestamp. | Proposed |
| FR-010 | The system must track thread workflow status (`new`, `in_progress`, `waiting`, `resolved`). | Every thread has one status value and status transitions are logged in order. | Proposed |
| FR-011 | The system must expose evidence links from assessments to source messages. | From any urgency or action recommendation, user can navigate to the originating message evidence. | Proposed |
| FR-012 | The system must safely handle unknown/unsupported sender types without blocking triage. | Messages with unsupported sender types remain processable and are flagged for review. | Proposed |

## Non-Functional Requirements

| ID | Requirement | Measurable Threshold | Status |
| --- | --- | --- | --- |
| NFR-001 | Triage readiness speed | For a batch of 100 inbound messages, prioritized queue and assessments are available within 2 minutes of ingestion start. | Proposed |
| NFR-002 | Queue interaction responsiveness | 95% of queue/filter interactions complete in 2 seconds or less during normal business usage. | Proposed |
| NFR-003 | Urgency assessment quality | On a human-labeled evaluation set, `critical`/`high` recall is at least 90%. | Proposed |
| NFR-004 | Recommendation coverage | At least 98% of non-resolved threads include one or more recommended next actions. | Proposed |
| NFR-005 | Audit completeness | 100% of urgency decisions and recommendations include traceable rationale and source evidence reference. | Proposed |
| NFR-006 | Operational availability | Feature is available to users at least 99.5% of monthly business hours. | Proposed |

## Constraints

| ID | Constraint | Status |
| --- | --- | --- |
| C-001 | The basic feature must operate on the provided message/data model before introducing new channel schemas. | Accepted |
| C-002 | Outbound decisions remain human-approved; no fully autonomous external action execution in v1. | Accepted |
| C-003 | Urgency taxonomy is fixed to four levels: critical, high, medium, low. | Accepted |
| C-004 | Assessments must preserve raw source message content for audit and review. | Accepted |
| C-005 | The feature must function even when sender type is unknown, external, or system-generated. | Accepted |

## Success Criteria

1. Property managers reduce median time-to-triage per incoming thread by at least 40% compared to baseline manual triage.
2. At least 90% of human-validated `critical`/`high` threads appear in the top 20% of the prioritized queue.
3. At least 95% of active threads have manager-rated "actionable" recommendations (rating scale agreed with operations team).
4. Missed urgent items (human-reviewed urgent threads initially shown as medium/low) remain below 2% per monthly review cycle.

## Key Entities

1. **Message**
Fields: `id`, `thread_id`, `thread_position`, `timestamp`, `from`, `to`, `cc`, `subject`, `body`, `attachments`, `read`.
2. **Sender Profile**
Fields: `name`, `email`, `type`, `role`, `unit`, `property_id`, `confidence`, `ambiguity_flag`.
3. **Thread**
Fields: `thread_id`, message list, latest state summary, urgency, risk tags, status, unresolved items.
4. **Triage Assessment**
Fields: sender classification, urgency, rationale, evidence references, timestamp, reviewer overrides.
5. **Recommended Action**
Fields: action text, suggested owner role, target response window, priority, status, linked evidence.
6. **Queue Item**
Fields: thread reference, display priority rank, urgency, property, sender type, workflow status.

## Dependencies

1. Access to accurate property metadata (`property_id`, manager ownership, unit references).
2. Agreed business rules for urgency and escalation handling.
3. Human review process for evaluating urgency and recommendation quality.
