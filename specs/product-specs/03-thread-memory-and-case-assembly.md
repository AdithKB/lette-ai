# Spec 03: Thread Memory and Case Assembly

## Intent Summary
This specification defines how canonical messages become coherent conversation threads, reusable memory, and manager-facing cases. The system should help operators work on operational issues, not disconnected message fragments.

The product promise depends on context continuity. A single message rarely contains enough information to decide what happened, what has already been promised, or who currently owns the next step.

## Problem Statement
Property management communication is fragmented across repeated complaints, forwarded messages, follow-ups, contractor replies, and status chasers. Managers do not think in terms of raw messages. They think in terms of issues like a leak, a rent dispute, or a prospect scheduling request.

If the system fails to assemble threads and cases correctly, the UI becomes noisy, memory becomes unreliable, and recommended actions lose credibility because they ignore the actual operational history.

## Scope
### In Scope
1. Group related messages into threads.
2. Attach reusable memory and historical facts to a thread.
3. Form cases as the operational unit of work above individual messages.
4. Support case-to-thread many-to-one relationships where relevant.
5. Keep thread and case status explicit even when automated linking is uncertain.
6. Preserve the ability to separate unrelated issues raised by the same sender.

### Out of Scope
1. Fully autonomous work-order execution.
2. Cross-system case synchronization.
3. Complex subcase hierarchies beyond what is needed for the PoC.
4. Long-term archival policy decisions.

## Users and Actors
1. Property manager, who needs one work item per real issue rather than per message.
2. Teammate or manager receiving a handoff, who needs continuity of history.
3. AI pipeline, which uses thread and case state as context for recommendations.
4. Reviewer, who may split or merge threads and cases when automation gets it wrong.

## Key Entities
1. Thread.
2. Case.
3. Message-to-thread link.
4. Thread memory item.
5. Case summary.
6. Linked entity reference.
7. Status.
8. Assignment.
9. Split or merge decision.

## Workflow Model
1. New canonical messages enter unresolved or provisionally linked thread state.
2. The system groups messages into conversation threads based on sender, entity, temporal proximity, and semantic continuity.
3. The system derives thread memory such as prior complaints, promises, known facts, and open blockers.
4. The system opens or updates a case when the messages describe a single operational issue.
5. The case becomes the manager-facing work object for queueing, ownership, and resolution.
6. If a thread drifts into a separate issue, the system supports thread split or new-case creation.
7. If two cases describe the same operational problem, the system supports visible merge decisions with audit history.

## State Model
### Thread States
1. `unresolved`
2. `active`
3. `waiting`
4. `closed`
5. `needs_review`

### Case States
1. `new`
2. `in_progress`
3. `waiting`
4. `resolved`
5. `reopened`

## User Scenarios and Testing
### Primary Scenarios
1. Three tenant messages about a heating issue over two days become one thread and one case with a running summary and open action history.
2. A tenant raises a maintenance complaint and then separately asks about parking; the system keeps those as separate cases even though the sender is the same.
3. A contractor reply joins the same case as the original tenant complaint because the property, issue type, and time window align.
4. A reviewer notices that two cases describe the same water leak and merges them without losing message history or audit trace.

### Acceptance Scenarios
1. Given semantically continuous follow-up messages, when thread assembly runs, then the messages appear in one ordered thread.
2. Given two distinct issue topics from the same sender, when case assembly runs, then the product creates separate cases.
3. Given a human split or merge decision, when the queue reloads, then the resulting case structure persists and remains auditable.
4. Given a reopened complaint after prior resolution, when a new message arrives, then the system can either reopen the case or create a new linked case visibly rather than silently overwriting history.

## Functional Requirements
| ID | Requirement | Status |
| --- | --- | --- |
| FR-001 | The system shall group related canonical messages into ordered conversation threads. | Proposed |
| FR-002 | The system shall create or update cases as the operational work unit above threads and messages. | Proposed |
| FR-003 | The system shall preserve links from each case to its contributing messages, threads, entities, and assignments. | Proposed |
| FR-004 | The system shall derive and store thread memory that captures prior facts, promises, and unresolved context. | Proposed |
| FR-005 | The system shall support distinct cases for separate issues raised by the same actor within the same broad conversation history. | Proposed |
| FR-006 | The system shall expose visible review states when thread or case assembly confidence is insufficient. | Proposed |
| FR-007 | The system shall support human split, merge, reopen, and relink actions for threads and cases. | Proposed |
| FR-008 | The system shall preserve prior case history when a resolved issue is reopened or linked to follow-up communication. | Proposed |
| FR-009 | The system shall maintain explicit thread and case status fields consumable by queue, timeline, and entity views. | Proposed |
| FR-010 | The system shall allow a contractor, landlord, and tenant to participate in the same case without collapsing them into one actor identity. | Proposed |

## Non-Functional Requirements
| ID | Requirement | Status |
| --- | --- | --- |
| NFR-001 | Case assembly shall create or update a case for 95 percent of messages that have enough context within 10 seconds of intake completion. | Proposed |
| NFR-002 | Thread message ordering shall remain stable across repeated reads of unchanged data. | Proposed |
| NFR-003 | Human split and merge corrections shall be reflected in queue and thread views within 1 minute. | Proposed |
| NFR-004 | The system shall preserve complete lineage from case to source messages for 100 percent of case records. | Proposed |
| NFR-005 | Recomputed summaries and memory views shall reference the same canonical message identifiers used elsewhere in the product. | Proposed |

## Constraints
| ID | Constraint | Status |
| --- | --- | --- |
| C-001 | Cases are the manager-facing unit of work even when threads remain the conversational unit of context. | Accepted |
| C-002 | Thread and case assembly must tolerate ambiguity and expose review states instead of silently forcing a single interpretation. | Accepted |
| C-003 | The PoC must preserve history of human split and merge decisions because those decisions affect trust and explainability. | Accepted |
| C-004 | Message, thread, and case identifiers must remain stable across downstream UI surfaces and audits. | Accepted |
| C-005 | Case formation must not assume one issue per sender or one sender per issue. | Accepted |

## Edge Cases
1. A single message contains two unrelated operational asks.
2. A case is reopened months later by a new message with sparse context.
3. A landlord and tenant both write about the same issue from different perspectives.
4. A contractor update arrives before the original tenant complaint is fully resolved into a case.
5. A reviewer splits a thread after downstream recommendations have already been generated.

## Dependencies
1. Canonical intake records from Spec 01.
2. Actor and entity linkage from Spec 02.
3. Queue, timeline, and audit specs that consume threads and cases.

## Assumptions
1. Managers prefer false-visible ambiguity over hidden misgrouping.
2. Cases can be represented without full work-order lifecycle modeling in the PoC.
3. Historical memory is useful only if tied back to stable source messages and entities.

## Success Criteria
1. Managers can open one case and understand the operational issue without reconstructing history manually.
2. Unrelated issues stop competing inside the same work item.
3. Human corrections to grouping persist across the product and remain auditable.
4. Downstream queue, timeline, and recommendation specs can use case and thread state as shared plumbing rather than rebuilding grouping logic.
