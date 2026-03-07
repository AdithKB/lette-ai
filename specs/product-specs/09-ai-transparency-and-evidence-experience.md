# Spec 09: AI Transparency and Evidence Experience

## Intent Summary
This specification defines how the product communicates that users are interacting with AI, how it explains its reasoning, and how it exposes the memory and evidence behind each answer, classification, or recommendation.

Transparency is not an afterthought in this product. It is part of the user-facing behavior and part of the trust model.

## Problem Statement
The product is expected to answer routine questions, recommend next actions, and potentially generate end-user-facing content. Users need to understand that AI is involved, what facts the answer relied on, and where uncertainty remains. Without explicit transparency, the system risks false authority. Without concise evidence presentation, the system becomes harder to trust than existing manual processes.

## Scope
### In Scope
1. Explicit AI disclosure on every AI-generated answer or message.
2. Natural-language explanation of why the system produced a classification, recommendation, or answer.
3. Source and memory references linked to displayed outputs.
4. Confidence and uncertainty language visible to managers.
5. Explanation patterns for both internal manager surfaces and end-user-visible answers.

### Out of Scope
1. Legal compliance programs beyond the transparency behaviors explicitly requested.
2. Long-form chain-of-thought exposure.
3. Public-facing marketing or branding language.
4. Full accessibility specification, although normal readability expectations still apply.

## Users and Actors
1. Property manager consuming AI triage outputs.
2. Tenant, landlord, contractor, or prospect receiving an AI-generated answer.
3. Reviewer checking whether the explanation is faithful to the evidence.
4. Developer diagnosing trust failures in the product experience.

## Key Entities
1. AI disclosure marker.
2. Explanation block.
3. Evidence reference.
4. Memory reference.
5. Confidence signal.
6. Uncertainty marker.
7. User-visible answer.

## Workflow Model
1. The system generates an internal or end-user-facing AI output.
2. The UI marks the output explicitly as AI-generated.
3. The system presents a concise explanation of what the output is based on.
4. The user can inspect linked messages, documents, or remembered facts that support the output.
5. If uncertainty is material, the explanation states that clearly rather than implying certainty.

## Explanation Rules
1. Every AI response shown to any end user must identify itself as AI.
2. Explanations should describe reasons and evidence, not hidden chain-of-thought.
3. Evidence references should be inspectable from the same screen where the output appears.
4. Confidence language must be proportional; the system should not sound certain when evidence is weak.
5. Transparency should increase trust without overwhelming the user with raw system internals.

## User Scenarios and Testing
### Primary Scenarios
1. A tenant-facing answer about WiFi includes clear AI disclosure and mentions that the answer is based on a linked building information document.
2. A manager sees an urgency score and can inspect the messages and prior memory items that drove it.
3. A landlord-facing response draft explains that it is AI-generated and based on the latest case update plus lease information.
4. A low-confidence recommendation visibly says what information is missing instead of presenting itself as complete.

### Acceptance Scenarios
1. Given any AI-generated answer shown to a non-manager user, when the answer renders, then explicit AI disclosure appears with the message.
2. Given a manager-facing recommendation, when the manager opens the explanation, then the referenced evidence and memory items are directly accessible.
3. Given a low-confidence output, when the explanation renders, then uncertainty language is visible and specific.
4. Given an answer grounded in documents, when the user inspects explanation details, then the supporting document reference is visible.

## Functional Requirements
| ID | Requirement | Status |
| --- | --- | --- |
| FR-001 | Every AI-generated answer or message presented to any user shall explicitly identify itself as AI-generated. | Proposed |
| FR-002 | The product shall provide a natural-language explanation for AI-generated classifications, recommendations, and answers. | Proposed |
| FR-003 | The product shall expose source-message, document, or memory references supporting each displayed AI output. | Proposed |
| FR-004 | The product shall display confidence or uncertainty signals for manager-facing AI outputs. | Proposed |
| FR-005 | End-user-visible answers shall explain the basis of the response in concise, understandable language. | Proposed |
| FR-006 | The product shall distinguish evidence-backed outputs from best-effort outputs that rely on incomplete information. | Proposed |
| FR-007 | The product shall allow managers to inspect supporting evidence from the same surface where the AI output is shown. | Proposed |
| FR-008 | The product shall preserve transparency markers when an AI output is edited or approved by a human, so the provenance remains clear. | Proposed |
| FR-009 | The product shall expose missing-information context when that information materially limits the answer or recommendation. | Proposed |
| FR-010 | The product shall reuse a consistent explanation pattern across queue, workspace, review, and end-user answer surfaces. | Proposed |

## Non-Functional Requirements
| ID | Requirement | Status |
| --- | --- | --- |
| NFR-001 | AI disclosure shall appear on 100 percent of AI-generated end-user-visible messages in acceptance tests. | Proposed |
| NFR-002 | Explanation details for already-generated outputs shall load within 1 second in 95 percent of tested cases. | Proposed |
| NFR-003 | Every manager-visible AI output shall have at least one inspectable evidence or memory reference. | Proposed |
| NFR-004 | Uncertainty markers shall render consistently for unchanged confidence states in regression tests. | Proposed |
| NFR-005 | Explanation copy shall remain concise enough to fit within the primary visible workspace without forcing modal-only access for 95 percent of tested outputs. | Proposed |

## Constraints
| ID | Constraint | Status |
| --- | --- | --- |
| C-001 | AI transparency is a core product requirement, not a later compliance enhancement. | Accepted |
| C-002 | Explanations must not expose hidden chain-of-thought or internal prompt text. | Accepted |
| C-003 | The product must balance transparency with readability; evidence is inspectable but not dumped wholesale by default. | Accepted |
| C-004 | Provenance must remain visible even when a human approves or edits the AI output. | Accepted |
| C-005 | End-user answers and internal manager views may differ in detail level, but both must preserve clear AI disclosure. | Accepted |

## Edge Cases
1. An answer uses both document grounding and remembered case facts.
2. A human heavily edits an AI draft before it is sent.
3. A low-confidence output still needs to be shown because no better answer exists.
4. A recommendation rests on one weak evidence item and one strong historical fact.
5. A translated or reformatted answer still needs intact provenance markers.

## Dependencies
1. Triage, document grounding, review, and workspace specs.
2. Audit spec for provenance retention.
3. Shared UI patterns for explanation and evidence display.

## Assumptions
1. Users trust concise, inspectable evidence more than opaque confidence labels.
2. AI disclosure is expected everywhere the model speaks, not only on external messages.
3. Explanation quality influences perceived product quality as much as raw answer quality.

## Success Criteria
1. No user mistakes an AI-generated answer for an unmarked human-authored response.
2. Managers can verify the reasoning behind important outputs without leaving the main workflow.
3. Transparency improves trust without overwhelming the interface.
4. The system’s memory and evidence model becomes visible and understandable in daily use.
