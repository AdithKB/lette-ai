# Spec 08: Exception Review and Human Controls

## Intent Summary
This specification defines the human-in-the-loop control plane: exception review, approvals, edits, rejections, and overrides for AI outputs that are low-confidence, high-risk, policy-sensitive, or operationally consequential.

A quality PoC should fail visibly under uncertainty. This spec makes that a product behavior rather than a slogan.

## Problem Statement
Property operations contain ambiguity, incomplete information, and cases where recommendations may be plausible but not reliable enough to execute or present without human judgment. If the system hides uncertainty, it creates false confidence. If it halts too often, it becomes unusable. The product needs an explicit middle path: best-effort output plus visible review and control points.

## Scope
### In Scope
1. Review queue for low-confidence or ambiguous outputs.
2. Human approval, edit, reject, and override controls.
3. Explicit review reasons such as identity ambiguity, policy risk, contradiction, or low-confidence recommendation.
4. Preservation of original AI outputs alongside human changes.
5. Review state visibility across queue, workspace, and audit surfaces.

### Out of Scope
1. Full approval-workflow engines with configurable org hierarchies.
2. Enterprise-grade permissions and segregation-of-duty rules.
3. Automatic escalation notifications.
4. External ticketing or workflow-system integration.

## Users and Actors
1. Property manager reviewing AI output before acting.
2. Team lead or senior reviewer for higher-risk decisions.
3. AI system producing outputs that may require confirmation.
4. Auditor or developer examining how a final decision was reached.

## Key Entities
1. Review item.
2. Review reason.
3. Human decision.
4. Override record.
5. Approval state.
6. Rejected output.
7. Revised output.
8. Review assignee.

## Workflow Model
1. An AI output is marked review-required because confidence, ambiguity, contradiction, or policy risk crosses a threshold.
2. The case appears in the review queue and in the main queue with a visible review marker.
3. A reviewer inspects the evidence, original output, and linked context.
4. The reviewer approves, edits, rejects, or overrides the output.
5. The chosen human decision becomes the active operational truth while the original AI output remains preserved.
6. The case exits or remains in review depending on whether open review items remain.

## Review Rules
1. Review is additive to normal triage; it does not hide the best-effort AI output.
2. The system must distinguish between approval of a recommendation and approval of an outbound response.
3. Human edits must preserve the original machine output for later comparison.
4. Rejection must capture a reason so model and policy issues can be learned from later.
5. Review-required status must remain visible anywhere the case appears until resolved.

## User Scenarios and Testing
### Primary Scenarios
1. Actor resolution is ambiguous between two tenants; the case enters review and the reviewer selects the correct tenant before normal work continues.
2. A recommendation suggests a landlord escalation on a legally sensitive issue; the manager edits the recommendation and records why.
3. A contradiction flag appears but the reviewer determines the remembered fact was stale, so they reject the warning and keep the case moving.
4. A low-confidence routine answer is approved quickly because the evidence is still sufficient.

### Acceptance Scenarios
1. Given a review-required triage output, when the reviewer opens the item, then the original output, confidence, evidence, and review reason are visible together.
2. Given a reviewer edit, when the decision is saved, then the edited version becomes active without erasing the original output.
3. Given a rejected output, when the case returns to the queue, then the review marker and rejection reason remain auditable.
4. Given no unresolved review items, when the reviewer approves the final item, then the case leaves review-required state.

## Functional Requirements
| ID | Requirement | Status |
| --- | --- | --- |
| FR-001 | The product shall provide a review queue for low-confidence, ambiguous, contradictory, or policy-sensitive AI outputs. | Proposed |
| FR-002 | The product shall allow reviewers to approve, edit, reject, or override AI-generated outputs. | Proposed |
| FR-003 | The product shall preserve the original AI output whenever a human changes the active decision. | Proposed |
| FR-004 | The product shall record explicit review reasons and human rationale for edits, rejections, and overrides. | Proposed |
| FR-005 | Review-required state shall be visible in the manager queue, thread workspace, and audit history. | Proposed |
| FR-006 | The product shall support review of actor resolution, triage classification, recommendation outputs, and policy warnings. | Proposed |
| FR-007 | Review actions shall update the active operational state used by downstream UI surfaces. | Proposed |
| FR-008 | The product shall support assignment of review items to a reviewer or team member. | Proposed |
| FR-009 | The product shall distinguish unresolved review items from historical completed review decisions. | Proposed |
| FR-010 | The product shall make it possible to continue using best-effort context while review is pending, unless an explicit block condition is recorded. | Proposed |

## Non-Functional Requirements
| ID | Requirement | Status |
| --- | --- | --- |
| NFR-001 | Review-required cases shall appear in review surfaces within 30 seconds of the triggering AI output being recorded. | Proposed |
| NFR-002 | Original and human-modified outputs shall remain jointly retrievable for at least 90 days. | Proposed |
| NFR-003 | Review decision save operations shall complete within 2 seconds for 95 percent of tested cases. | Proposed |
| NFR-004 | Every completed review action shall include actor identity, timestamp, decision type, and reason fields. | Proposed |
| NFR-005 | The product shall support deterministic rendering of active versus superseded outputs in automated regression tests. | Proposed |

## Constraints
| ID | Constraint | Status |
| --- | --- | --- |
| C-001 | Human judgment remains required before consequential or high-risk actions in the PoC. | Accepted |
| C-002 | Review must be visible and operational, not buried as debug metadata. | Accepted |
| C-003 | The product should avoid both silent autonomy and brittle hard-stop behavior. | Accepted |
| C-004 | Review flows must preserve original AI outputs because trust depends on seeing what changed. | Accepted |
| C-005 | Enterprise workflow orchestration and RBAC are outside the current scope. | Accepted |

## Edge Cases
1. A case has multiple simultaneous review reasons.
2. Two reviewers disagree on an override.
3. A reviewer edits a recommendation after the case status already changed.
4. The original AI output later becomes unavailable but its structured fields remain in history.
5. A routine low-confidence item should remain workable while waiting for review.

## Dependencies
1. Triage, queue, workspace, and audit specs.
2. Policy spec for review-triggering rules.
3. Shared identity of human actors performing review.

## Assumptions
1. Review volume should be manageable because only material uncertainty or risk should trigger it.
2. Managers need to compare machine output and human correction side by side.
3. Review is a product feature for trust, not just a debugging tool.

## Success Criteria
1. Low-confidence or risky AI outputs never disappear into the normal queue without visible review state.
2. Human decisions become the active truth without destroying machine history.
3. Review reasons produce actionable learning signals for later system improvement.
4. Managers perceive the system as controlled and inspectable rather than opaque or fragile.
