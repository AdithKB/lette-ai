# Spec 05: Manager Priority Queue and Dashboard

## Intent Summary
This specification defines the main manager-facing command surface: the priority queue and dashboard that show what needs attention now, why it matters, and what work is aging or blocked.

The queue is the daily operating system of the product. If it is noisy, unstable, or visually shallow, the overall product promise collapses even if the underlying AI is strong.

## Problem Statement
Property managers start their day by deciding what to address first. They need a queue that reflects urgency, risk, aging, assignment, unanswered items, and pending human review. They also need the surrounding dashboard context to see workload, blockers, and critical changes without drilling into every thread.

The current package split treats queue behavior, dashboard quality, and filters as separate small items. In practice they form one product surface and should be specified together.

## Scope
### In Scope
1. Case-based queue as the primary worklist.
2. Dashboard summary panels for workload, aging, risk, and review backlog.
3. Sorting and filtering across core operational dimensions.
4. Visual distinction for critical, overdue, blocked, and low-confidence work.
5. Direct entry into thread, entity, review, and audit surfaces from queue items.
6. State persistence for manager-selected filters and views.

### Out of Scope
1. Notification delivery systems.
2. Enterprise analytics or executive reporting beyond dashboard-level operational summaries.
3. Fine-grained role-based access control.
4. Global search beyond queue and linked-navigation needs.

## Users and Actors
1. Primary property manager.
2. Team lead balancing workload across operators.
3. Reviewer monitoring ambiguous or high-risk items.
4. Operations owner evaluating queue health and backlog.

## Key Entities
1. Queue item.
2. Dashboard view.
3. Filter set.
4. Sort profile.
5. Review backlog counter.
6. Aging bucket.
7. Workload snapshot.
8. Assignment summary.

## Workflow Model
1. The manager lands on the dashboard and sees queue health at a glance.
2. The default queue sorts cases using urgency, risk, aging, and unanswered state.
3. The manager applies filters such as property, actor role, status, topic, review state, or assignee.
4. The dashboard reflects the same underlying case state as the queue to avoid divergent truths.
5. Clicking a queue item opens the thread workspace in context.
6. The manager can return to the queue without losing filter state.

## Display Rules
1. Cases, not messages, are the default row type.
2. Queue rows must expose enough information to decide whether to open the case.
3. Queue ordering must be understandable. If an item appears above another, the UI should expose the top ranking reasons.
4. The dashboard must make backlog visible, not decorative.
5. Review-required items must remain distinguishable from normal work items.

## User Scenarios and Testing
### Primary Scenarios
1. A manager opens the queue and immediately sees a critical habitability case above low-risk routine questions.
2. A team lead filters to one property and sees only unresolved, unassigned, high-aging cases for that site.
3. A reviewer filters to low-confidence or contradiction-flagged items and works through them as a batch.
4. A manager returns from a case workspace to the queue and keeps the same filter and scroll state.

### Acceptance Scenarios
1. Given a mix of critical, aging, and routine cases, when the default queue loads, then the highest-priority cases appear first with visible ranking reasons.
2. Given an active filter set, when the manager navigates into and back from a case, then the prior filter state remains intact.
3. Given a dashboard showing review backlog, when a case leaves review-required state, then the backlog counters update accordingly.
4. Given no cases for a selected filter combination, when the queue renders, then the UI shows an explicit empty state rather than an ambiguous blank list.

## Functional Requirements
| ID | Requirement | Status |
| --- | --- | --- |
| FR-001 | The product shall present a case-based priority queue as the primary manager worklist. | Proposed |
| FR-002 | The queue shall support sorting by urgency, risk, aging, unanswered state, and review requirement. | Proposed |
| FR-003 | The queue shall support filtering by property, actor role, topic, status, assignee, and review state. | Proposed |
| FR-004 | Each queue row shall display case summary, linked property or unit context, current status, assignment, and top triage signals. | Proposed |
| FR-005 | The dashboard shall expose workload summaries including open cases, critical cases, aging backlog, and review backlog. | Proposed |
| FR-006 | The UI shall expose why a case ranks highly in the queue using visible priority reasons. | Proposed |
| FR-007 | The queue shall link directly to thread workspace, entity pages, review flows, and audit history for a case. | Proposed |
| FR-008 | The product shall preserve manager filter and sort state during normal queue-to-case navigation. | Proposed |
| FR-009 | The queue shall distinguish blocked, overdue, review-required, and newly arrived cases visually. | Proposed |
| FR-010 | The product shall support saved default queue views at least at the individual manager level. | Proposed |

## Non-Functional Requirements
| ID | Requirement | Status |
| --- | --- | --- |
| NFR-001 | Default queue load for the first 100 visible cases shall complete within 3 seconds in the PoC environment. | Proposed |
| NFR-002 | Queue ordering for unchanged case data shall remain stable across repeated refreshes. | Proposed |
| NFR-003 | Manager-selected filter and sort state shall survive intra-session navigation for 100 percent of tested flows. | Proposed |
| NFR-004 | Dashboard counters shall reflect case-state changes within 30 seconds of those changes being committed. | Proposed |
| NFR-005 | Empty, loading, and error states shall be explicitly distinguishable in the queue and dashboard surfaces. | Proposed |

## Constraints
| ID | Constraint | Status |
| --- | --- | --- |
| C-001 | The primary row type is the case because managers organize work by issues rather than messages. | Accepted |
| C-002 | Queue ranking must be explainable enough for operators to trust why an item is above another. | Accepted |
| C-003 | The product is a quality PoC and does not require enterprise notification, RBAC, or analytics suites here. | Accepted |
| C-004 | The dashboard and queue must reflect the same underlying case truth and cannot drift into separate prioritization systems. | Accepted |
| C-005 | Review backlog is a first-class operational concept and cannot be hidden behind secondary navigation. | Accepted |

## Edge Cases
1. A case is high risk but low urgency; the queue should still make the difference understandable.
2. A manager has no assigned cases but many review-required items.
3. Filter combinations produce zero results.
4. Two cases have the same computed rank and need deterministic tiebreaking.
5. A case changes priority while the manager is viewing the queue.

## Dependencies
1. Case and triage specs.
2. Review, entity, and workspace specs.
3. Audit and metrics spec for dashboard summaries.

## Assumptions
1. The queue is the primary product landing surface for managers.
2. Ranking transparency matters almost as much as ranking quality.
3. Visual polish is part of functional value because the product is judged through operator workflow speed.

## Success Criteria
1. Managers can identify the next highest-value work item without opening multiple threads.
2. Teams can batch work by property, status, or review state without rebuilding ad hoc spreadsheets.
3. The dashboard surfaces real operational backlog rather than decorative metrics.
4. Queue interactions remain stable enough that users trust the system as their daily worklist.
