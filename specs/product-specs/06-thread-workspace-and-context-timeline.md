# Spec 06: Thread Workspace and Context Timeline

## Intent Summary
This specification defines the main per-case workspace where a manager reconstructs what happened, reviews AI reasoning in context, and decides what to do next. The workspace centers on the thread timeline, not on disconnected widgets.

The queue answers "what matters." The thread workspace answers "what actually happened here." Both are necessary.

## Problem Statement
Managers cannot act confidently from a queue row alone. They need the message history, lease context, maintenance history, prior actions, linked documents, contradictions, and recommended next steps in one coherent workspace. If this material is scattered across tabs or modal dead ends, the product recreates the same context-hunting burden it claims to remove.

## Scope
### In Scope
1. Case-level workspace anchored around an ordered thread timeline.
2. Context panel showing linked facts, lease state, property and unit context, past actions, and current triage outputs.
3. Evidence and reasoning visibility adjacent to the underlying messages.
4. Jump links to entity pages, documents, review decisions, and audit events.
5. Timeline rendering for inbound messages, internal notes, actions, and overrides.

### Out of Scope
1. Full document editing.
2. Vendor-dispatch execution consoles.
3. Complex kanban or project-management layouts.
4. Enterprise collaboration chat.

## Users and Actors
1. Property manager working the case.
2. Team lead reviewing historical handling.
3. Reviewer validating a low-confidence or high-risk output.
4. Future teammate receiving a handoff.

## Key Entities
1. Workspace view.
2. Timeline event.
3. Context panel.
4. Evidence panel.
5. Current recommendation set.
6. Prior action event.
7. Internal note.
8. Override marker.

## Workflow Model
1. The manager opens a case from the queue.
2. The workspace loads the ordered timeline of relevant messages and operational events.
3. Adjacent panels surface the active summary, linked entities, lease facts, open questions, and recommendations.
4. The manager inspects evidence or rationale inline with the item that triggered it.
5. The manager can move from a thread event to supporting entity or document context without losing the current case frame.
6. The manager records an action, note, or override and sees it enter the same timeline.

## Layout Rules
1. The timeline is the spine of the workspace.
2. Context shown in side panels must stay scoped to the current case and thread unless the manager intentionally broadens the view.
3. Evidence should appear close to the classification or recommendation it supports.
4. Internal notes and system actions must be visually distinct from customer-facing messages.
5. Historical actions and overrides are part of the context, not secondary metadata.

## User Scenarios and Testing
### Primary Scenarios
1. A manager opens a heating complaint case and sees tenant messages, contractor updates, the current lease context, prior missed appointment, and the latest recommended action in one place.
2. A reviewer examines why a contradiction flag fired and can jump from the warning directly to the conflicting prior promise in the timeline.
3. A new teammate receives a handoff and can understand the case by reading the timeline and context panel without asking for a manual summary.
4. A manager adds an internal note and sees it become part of the case history immediately.

### Acceptance Scenarios
1. Given a case with multiple message participants and prior actions, when the workspace opens, then all events appear in an ordered timeline with clear event types.
2. Given a recommendation with supporting evidence, when the manager expands details, then the source message and memory reference are directly accessible.
3. Given a note or override added by the manager, when the workspace refreshes, then that event appears in the same timeline order as other case events.
4. Given navigation to an entity page and back, when the manager returns, then the current workspace context is preserved.

## Functional Requirements
| ID | Requirement | Status |
| --- | --- | --- |
| FR-001 | The product shall provide a case workspace centered on an ordered thread timeline. | Proposed |
| FR-002 | The workspace shall display inbound messages, internal notes, recommendations, overrides, and prior actions as timeline events. | Proposed |
| FR-003 | The workspace shall surface linked entity context including property, unit, lease, and actor details relevant to the case. | Proposed |
| FR-004 | The workspace shall show current triage outputs, missing-information items, contradiction flags, and recommended actions without requiring separate navigation. | Proposed |
| FR-005 | The workspace shall provide direct access to evidence snippets and memory references supporting displayed AI outputs. | Proposed |
| FR-006 | The workspace shall distinguish customer-originated events, internal notes, and system-generated events clearly. | Proposed |
| FR-007 | The workspace shall preserve case context when a manager navigates temporarily to linked entity or document surfaces. | Proposed |
| FR-008 | The workspace shall allow internal notes and action records to be added as first-class timeline events. | Proposed |
| FR-009 | The workspace shall expose case status, assignment, and review state in a persistent position. | Proposed |
| FR-010 | The workspace shall support direct handoff by making the visible case history sufficient for a new operator to understand the situation. | Proposed |

## Non-Functional Requirements
| ID | Requirement | Status |
| --- | --- | --- |
| NFR-001 | The initial workspace view for a case with up to 200 timeline events shall load within 4 seconds in the PoC environment. | Proposed |
| NFR-002 | Timeline ordering shall remain stable and deterministic for unchanged event timestamps and identifiers. | Proposed |
| NFR-003 | Navigation from queue to workspace and back shall preserve user context in 100 percent of tested intra-session flows. | Proposed |
| NFR-004 | Evidence expansion shall complete within 1 second for already-indexed references in 95 percent of tested cases. | Proposed |
| NFR-005 | Notes, overrides, and status changes shall appear in the workspace timeline within 30 seconds of being recorded. | Proposed |

## Constraints
| ID | Constraint | Status |
| --- | --- | --- |
| C-001 | The thread workspace must gather context into one place because reducing context-hunting is a primary product goal. | Accepted |
| C-002 | Timeline and context panels must share the same underlying case truth as the queue and audit surfaces. | Accepted |
| C-003 | The PoC requires product-caliber usability and cannot rely on placeholder internal-tool ergonomics. | Accepted |
| C-004 | Evidence visibility is mandatory for high-risk and low-confidence outputs shown in the workspace. | Accepted |
| C-005 | Workspace state must tolerate incomplete data because some entity, policy, or document links may still be unresolved. | Accepted |

## Edge Cases
1. A case contains many short back-and-forth messages that could overwhelm the timeline.
2. Several recommendations exist from different triage versions.
3. A linked document is unavailable temporarily but its metadata remains relevant.
4. A reopened case mixes old history with a new incident burst.
5. The manager needs to compare current and overridden recommendations side by side.

## Dependencies
1. Queue, case, triage, entity, and audit specs.
2. Document grounding and policy specs.
3. Shared canonical timeline event plumbing.

## Assumptions
1. A coherent thread workspace is the highest-leverage place to expose explainability.
2. Operators prefer one dense but readable context surface over multiple sparse tabs.
3. Case history loses value if notes and actions are stored outside the visible narrative.

## Success Criteria
1. Managers can reconstruct the case history from the workspace without opening external systems.
2. Evidence and reasoning are inspectable at the point of decision.
3. Handoffs become faster because the case narrative is already assembled.
4. The workspace acts as the operational center of gravity for the product, not a shallow detail page.
