# Spec 04: Triage Assessment and Recommended Actions

## Intent Summary
This specification defines how the system interprets message and thread content into structured triage signals: intent, topic, extracted facts, urgency, risk, missing information, contradiction flags, and recommended next actions.

This is the decision-support core of the product. The purpose is not merely to summarize messages. The purpose is to make the next operational move obvious, explainable, and actionable.

## Problem Statement
Property managers lose time not because messages are unreadable, but because they must repeatedly determine what kind of issue they are seeing, whether it is urgent, what information is missing, what previous promises exist, and which action should happen next. Those judgments are difficult to standardize without structured extraction and explicit recommendations.

A weak triage layer creates a polished but shallow product. Managers may see nice summaries but still have to do the real decision work themselves.

## Scope
### In Scope
1. Extract intent, topic, and operational fields from messages and threads.
2. Score urgency and risk with rationale.
3. Detect missing information that blocks action.
4. Detect contradictions against known facts, prior thread history, lease context, or prior promises.
5. Generate recommended next actions with owner and due-target suggestions.
6. Preserve evidence and confidence for every generated output.

### Out of Scope
1. Fully autonomous execution of recommended actions.
2. Formal legal advice.
3. Portfolio-level policy authoring, which is defined in a separate policy spec.
4. Model-training workflows.

## Users and Actors
1. Property manager, who wants to know what matters, why, and what to do next.
2. Reviewer, who evaluates low-confidence or high-risk triage outputs.
3. AI pipeline, which consumes thread, entity, and policy context.
4. Team lead, who audits whether prioritization and recommendations are sensible.

## Key Entities
1. Triage assessment.
2. Intent classification.
3. Structured extraction set.
4. Urgency score.
5. Risk tag set.
6. Missing-information item.
7. Contradiction flag.
8. Recommended action.
9. Evidence snippet.
10. Confidence score.

## Workflow Model
1. The system receives a canonical message plus thread, case, entity, and document context.
2. It extracts normalized operational facts such as issue type, dates, unit, amounts, requested times, names, and referenced assets.
3. It classifies the message and thread into one or more topics and intents.
4. It scores urgency and risk using explicit rationales grounded in evidence.
5. It identifies missing information that prevents a confident or executable recommendation.
6. It checks for contradictions against remembered facts, documented policy, and prior commitments.
7. It generates one or more recommended next actions with suggested owner and timing.
8. It exposes confidence, rationale, and evidence for review or manager use.

## Decision Rules
1. Urgency and risk are separate dimensions. A low-urgency item may still carry legal or reputational risk.
2. Missing information is an actionable output, not just a failure mode.
3. Contradiction flags must point to the conflicting memory, promise, or record that triggered the flag.
4. Recommendations must be phrased as operational actions a manager can take, delegate, or reject.
5. Low confidence is a visible state that can route work into review without suppressing the best-effort recommendation.
6. The system must prefer explicit escalation to empty refusal when evidence is partial but action may still be approximated safely.

## User Scenarios and Testing
### Primary Scenarios
1. A tenant reports no heat during winter; the system classifies it as maintenance, marks urgency `critical`, tags habitability risk, and recommends immediate dispatch plus tenant acknowledgment.
2. A landlord asks why rent has not posted; the system extracts payment context, identifies required ledger evidence as missing, and recommends an internal follow-up rather than a tenant-facing answer.
3. A contractor says they completed the repair, but the existing thread says access was never granted; the system flags a contradiction and recommends manager review.
4. A prospect asks for WiFi password and nearby amenities; the system identifies a routine inquiry, pulls grounded context if available, and suggests a low-risk response path.

### Acceptance Scenarios
1. Given a clear emergency maintenance message, when triage runs, then urgency, risk, rationale, and recommended action all reference the triggering evidence.
2. Given insufficient detail to dispatch work, when triage runs, then the output includes explicit missing-information items and suggested clarification questions.
3. Given a new message that conflicts with remembered facts, when triage runs, then the contradiction result points to the conflicting record.
4. Given a low-confidence classification, when triage completes, then the manager still receives a best-effort recommendation and a visible review state.

## Functional Requirements
| ID | Requirement | Status |
| --- | --- | --- |
| FR-001 | The system shall extract message- and thread-level intent and topic classifications relevant to property operations. | Proposed |
| FR-002 | The system shall extract concrete operational fields including dates, unit references, issue types, names, amounts, and requested times when such evidence exists. | Proposed |
| FR-003 | The system shall assign urgency using the levels critical, high, medium, and low. | Proposed |
| FR-004 | The system shall assign one or more risk tags from at least habitability, safety, legal, financial, and reputational categories. | Proposed |
| FR-005 | The system shall provide rationale and evidence snippets for every urgency, risk, and recommendation output. | Proposed |
| FR-006 | The system shall detect information gaps that materially block recommended action and represent them as explicit missing-information outputs. | Proposed |
| FR-007 | The system shall detect contradictions against known facts, thread history, lease context, or prior promises and expose the conflicting references. | Proposed |
| FR-008 | The system shall generate one or more recommended next actions with suggested owner and due-target guidance. | Proposed |
| FR-009 | The system shall support multiple recommended actions per case when the issue requires parallel or staged follow-up. | Proposed |
| FR-010 | The system shall preserve confidence values and review flags for all generated triage outputs. | Proposed |
| FR-011 | The system shall produce a best-effort response path even when information is incomplete, unless the issue is explicitly blocked for safety or policy reasons. | Proposed |
| FR-012 | The system shall allow human overrides of triage outputs without destroying the original generated assessment. | Proposed |

## Non-Functional Requirements
| ID | Requirement | Status |
| --- | --- | --- |
| NFR-001 | Initial triage assessment for a newly accepted message shall complete within 15 seconds for 95 percent of PoC requests. | Proposed |
| NFR-002 | Every generated triage output shall reference at least one canonical source message or memory item as evidence. | Proposed |
| NFR-003 | Triage outputs shall be reproducible enough that unchanged inputs produce the same schema fields and severity labels in automated regression tests. | Proposed |
| NFR-004 | Confidence, risk, and missing-information outputs shall be structured and machine-readable for 100 percent of generated assessments. | Proposed |
| NFR-005 | The system shall retain prior triage versions for at least 90 days so human overrides can be compared against original outputs. | Proposed |

## Constraints
| ID | Constraint | Status |
| --- | --- | --- |
| C-001 | Recommendations support human decisions and do not independently trigger outbound communication or vendor dispatch in the PoC. | Accepted |
| C-002 | Triage outputs must remain explainable because urgency and recommendation errors carry operational risk. | Accepted |
| C-003 | Missing information and contradiction detection are part of the primary triage surface, not optional add-ons. | Accepted |
| C-004 | Best-effort answering is required, but the product must still surface when confidence is low or policy review is needed. | Accepted |
| C-005 | Formal policy and autonomy settings are controlled by a separate portfolio policy specification. | Accepted |

## Edge Cases
1. A single message contains both a routine question and an urgent maintenance complaint.
2. The same thread escalates from low urgency to critical because new evidence appears.
3. A contradiction exists because the remembered fact is stale or was previously entered incorrectly.
4. The manager receives a vague complaint with no unit number, no date, and no contact callback details.
5. The best operational action is to do nothing until another team supplies missing information.

## Dependencies
1. Intake, actor, thread, and case plumbing from earlier specs.
2. Policy, review, and document grounding specs.
3. Audit and observability spec for version history and debugging.

## Assumptions
1. Structured extraction must serve both UI display and downstream workflow logic.
2. The system can combine source text, historical memory, and policy context in one triage assessment.
3. Human reviewers want to compare generated outputs against evidence rather than receive opaque scores.

## Success Criteria
1. Managers can answer "what is this," "how urgent is it," and "what should happen next" from one triage view.
2. Missing information and contradictions surface early enough to change behavior rather than appearing as postmortem notes.
3. The product reduces the amount of manual interpretation required before first action.
4. Review and override flows can operate on preserved triage versions and evidence trails.
