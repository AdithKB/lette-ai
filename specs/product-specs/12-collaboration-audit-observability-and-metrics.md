# Spec 12: Collaboration, Audit, Observability, and Metrics

## Intent Summary
This specification defines the operational plumbing that turns the product into a team system rather than a solo inbox tool: assignment, handoff notes, status transitions, audit trail, developer observability, and measurable outcome tracking.

This material is easy to under-specify because it is not the flashy AI surface. That would be a mistake. Without this plumbing, the product becomes hard to operate, debug, or improve.

## Problem Statement
Property communication handling is collaborative. Cases get assigned, handed off, paused, reopened, and resolved by different people. At the same time, the AI stack needs traceability so developers can inspect prompts, tool usage, failures, and model behavior. Finally, the team needs outcome metrics to know whether the product is actually improving triage speed and trust.

The existing split treats these concerns as scattered follow-on items. They should instead be one integrated operational specification because they all depend on durable event history.

## Scope
### In Scope
1. Assignment and status transitions.
2. Internal notes and handoff support.
3. Durable audit trail of recommendations, overrides, actions, and state changes.
4. Developer-facing tracing and observability for AI runs and failures.
5. Outcome metrics for triage speed, time-to-first-action, priority quality, SLA misses, and trust signals.

### Out of Scope
1. Enterprise analytics platforms.
2. Notification delivery.
3. Full org-chart and permission management.
4. Production-grade compliance retention programs.

## Users and Actors
1. Property manager owning a case.
2. Teammate receiving a handoff.
3. Team lead reviewing workload and case history.
4. Developer diagnosing AI behavior.
5. Product owner measuring whether the PoC works.

## Key Entities
1. Assignment.
2. Status transition.
3. Internal note.
4. Handoff record.
5. Audit event.
6. AI trace reference.
7. Failure event.
8. Outcome metric record.
9. SLA clock.

## Workflow Model
1. A case is assigned to a manager and enters an explicit status.
2. Work proceeds through notes, recommendations, reviews, overrides, and actions.
3. Every meaningful change emits an audit event linked to the case and underlying evidence.
4. AI runs emit developer-observable traces for prompts, tools, and failures.
5. Outcome metrics aggregate from these operational events into product-level measures.
6. Handoffs rely on the same durable event history rather than separate shadow notes.

## Operational Rules
1. Assignment and status must be explicit because unowned work gets dropped.
2. Audit history should tell the story of what the system suggested, what humans changed, and what happened next.
3. Developer observability is required even in a PoC because agent systems fail opaquely without tracing.
4. Metrics should be outcome-oriented, not vanity counters.
5. Collaboration events belong in the same canonical history model as recommendations and overrides.

## User Scenarios and Testing
### Primary Scenarios
1. A manager assigns a maintenance case to a teammate with a note explaining the blocker; the teammate opens the case later and sees the full handoff context.
2. A reviewer overrides a recommendation; the audit history shows the original output, the override, and the resulting status change.
3. A developer inspects a failed triage run and finds the relevant AI trace linked from the case history.
4. A product owner checks whether critical cases are receiving faster first action after rollout.

### Acceptance Scenarios
1. Given a case reassignment, when the change is saved, then assignment, note, and timestamp all appear in the case history and audit trail.
2. Given a status transition from `new` to `in_progress`, when the queue refreshes, then the new status is reflected consistently across queue and workspace surfaces.
3. Given an AI failure during triage, when a developer inspects the case, then a linked trace or failure record is available.
4. Given accumulated operational history, when outcome metrics are computed, then median triage time and time-to-first-action can be derived from durable timestamps.

## Functional Requirements
| ID | Requirement | Status |
| --- | --- | --- |
| FR-001 | The product shall support explicit case assignment to a manager or teammate. | Proposed |
| FR-002 | The product shall support the case statuses new, in_progress, waiting, resolved, and reopened. | Proposed |
| FR-003 | The product shall support internal notes and handoff records linked to cases. | Proposed |
| FR-004 | The product shall record a durable audit trail for recommendations, overrides, approvals, rejections, status changes, assignments, and outbound action records. | Proposed |
| FR-005 | The product shall preserve who performed each audited action and when it occurred. | Proposed |
| FR-006 | The product shall expose developer-observable traces or failure records for AI runs associated with a case. | Proposed |
| FR-007 | The product shall track outcome metrics including triage time, time-to-first-action, priority quality, SLA misses, and user trust indicators. | Proposed |
| FR-008 | Queue, workspace, and entity surfaces shall reflect current assignment and status consistently. | Proposed |
| FR-009 | Handoff support shall rely on visible case history rather than hidden private state. | Proposed |
| FR-010 | The product shall retain historical links between operational events and the AI outputs or evidence that motivated them. | Proposed |

## Non-Functional Requirements
| ID | Requirement | Status |
| --- | --- | --- |
| NFR-001 | Audit events for user-visible actions shall be persisted within 5 seconds of the triggering action in 95 percent of tested flows. | Proposed |
| NFR-002 | Assignment and status changes shall propagate to queue and workspace views within 30 seconds. | Proposed |
| NFR-003 | Developer trace links shall be available for 95 percent of AI runs that reach execution in the PoC environment. | Proposed |
| NFR-004 | Outcome metrics shall be refreshable at least daily from durable event history without manual reconstruction. | Proposed |
| NFR-005 | Audit history shall remain queryable for at least 90 days in the PoC environment. | Proposed |

## Constraints
| ID | Constraint | Status |
| --- | --- | --- |
| C-001 | Collaboration, audit, and observability are part of the core PoC because the product is team-operated and AI-heavy. | Accepted |
| C-002 | The system does not require enterprise notification or compliance tooling in this phase. | Accepted |
| C-003 | Outcome metrics must be grounded in durable operational events, not manual anecdotes. | Accepted |
| C-004 | Developer observability must cover prompts, tool usage, traces, and failures sufficiently to debug agent behavior. | Accepted |
| C-005 | Audit history must share canonical identifiers with queue, workspace, review, and entity surfaces. | Accepted |

## Edge Cases
1. A case changes assignee several times in one day.
2. A status change occurs automatically after a human override.
3. An AI trace is missing because the run failed early.
4. A reopened case should count differently in outcome metrics than a net-new case.
5. A handoff note references a document or message that later becomes unavailable.

## Dependencies
1. Case, review, queue, workspace, and transparency specs.
2. AI execution plumbing and trace capture from the architecture baseline.
3. Shared event and provenance model across the product.

## Assumptions
1. Team collaboration and AI observability both depend on the same durable event history.
2. Outcome metrics should be narrow and operationally meaningful in the PoC.
3. Managers need explicit ownership and status even when AI is doing much of the first-pass interpretation.

## Success Criteria
1. No important case is effectively unowned because assignment and status are explicit.
2. The audit trail can explain what the AI suggested, what humans changed, and what happened next.
3. Developers can debug agent behavior from product-linked traces rather than guesswork.
4. The team can measure whether the product improves triage speed, response timing, and trust.
