# Spec 10: Document Grounding and Routine Q&A

## Intent Summary
This specification defines how owners and managers attach operational documents to entities and how the product uses those documents, together with remembered context, to answer routine questions reliably.

Routine questions are an important part of the product promise. The system should reduce repetitive human work by grounding answers in actual property information rather than generic model behavior.

## Problem Statement
Property operations depend on leases, handbooks, WiFi instructions, move-in documents, amenity details, access guidance, and similar operational documents. Managers answer the same questions repeatedly. Without structured document grounding, AI answers become inconsistent, hard to trust, and disconnected from the actual portfolio.

## Scope
### In Scope
1. Attach documents to relevant entities such as property, unit, lease, tenant, landlord, or contractor.
2. Preserve document metadata, provenance, and association history.
3. Use attached documents and remembered operational context to answer routine questions.
4. Expose the document sources behind an answer.
5. Distinguish grounded answers from best-effort answers when no source exists.

### Out of Scope
1. Broad enterprise document management.
2. Full-text global search as a standalone product feature.
3. Complex retention or legal hold tooling.
4. Autonomous outbound document collection.

## Users and Actors
1. Owner or operator uploading portfolio documents.
2. Property manager using the documents in daily triage.
3. End user receiving a routine answer grounded in those documents.
4. Reviewer validating that an answer was grounded correctly.

## Key Entities
1. Document.
2. Document attachment link.
3. Document source excerpt.
4. Grounded answer.
5. Answer provenance set.
6. Unsupported-question marker.
7. Entity-document association.

## Workflow Model
1. A user uploads or links a document to an entity.
2. The system records the document, its metadata, and its relationship to the entity.
3. A routine question arrives through a thread or direct manager query.
4. The system retrieves relevant attached documents and related memory.
5. It generates an answer grounded in those sources or produces a best-effort escalation path when no reliable source exists.
6. The answer exposes the supporting document references and uncertainty level.

## Grounding Rules
1. Documents must remain linked to explicit entities so retrieval stays operationally scoped.
2. The answer should prefer portfolio documents over generic model knowledge when both are available.
3. When no document supports the answer, the system should say that clearly and escalate or request clarification rather than fabricate certainty.
4. Source references should be specific enough for a manager to verify them quickly.
5. Routine Q&A may still use thread or entity memory in addition to documents, but provenance must distinguish the two.

## User Scenarios and Testing
### Primary Scenarios
1. A tenant asks for the building WiFi password and the answer cites the property handbook where that password is stored.
2. A prospect asks whether a grocery store is nearby; the system answers only if that information exists in a linked property document or stored property facts, otherwise it gives a best-effort but clearly bounded reply.
3. A contractor asks for access instructions and receives an AI-marked response grounded in building-entry documentation.
4. A manager asks what rent applies to a property and the answer cites the linked lease or pricing document.

### Acceptance Scenarios
1. Given a question with direct support in an attached document, when the system answers, then the output includes a document reference and AI disclosure.
2. Given no supporting document for the requested fact, when the system answers, then it states the limitation and suggests escalation or clarification rather than implying a grounded answer exists.
3. Given multiple linked documents, when the answer is generated, then the chosen references remain inspectable.
4. Given a document linked to a specific property, when a question concerns another property, then the system does not cite the unrelated document as supporting evidence.

## Functional Requirements
| ID | Requirement | Status |
| --- | --- | --- |
| FR-001 | The product shall allow documents to be attached to property, unit, lease, tenant, landlord, and contractor entities. | Proposed |
| FR-002 | The product shall preserve document metadata and entity-association history for attached documents. | Proposed |
| FR-003 | The product shall use attached documents and related memory to answer routine operational questions. | Proposed |
| FR-004 | The product shall expose supporting document references for grounded answers. | Proposed |
| FR-005 | The product shall distinguish grounded answers from best-effort answers when no reliable source is available. | Proposed |
| FR-006 | The product shall support routine question categories including rent, access, amenities, property instructions, and contact-routing information. | Proposed |
| FR-007 | The product shall allow managers to inspect which documents contributed to a given answer. | Proposed |
| FR-008 | The product shall preserve AI disclosure and confidence language for document-grounded answers. | Proposed |
| FR-009 | The product shall support unanswered or unsupported question outcomes that route to manager escalation when necessary. | Proposed |
| FR-010 | The product shall keep entity scoping explicit so documents attached to one property or lease are not implicitly treated as global truth. | Proposed |

## Non-Functional Requirements
| ID | Requirement | Status |
| --- | --- | --- |
| NFR-001 | Newly attached documents shall become available for answer grounding within 5 minutes in the PoC environment. | Proposed |
| NFR-002 | Grounded answers shall include at least one inspectable source reference for 100 percent of acceptance-tested grounded responses. | Proposed |
| NFR-003 | Routine answer generation for previously indexed documents shall complete within 10 seconds for 95 percent of tested requests. | Proposed |
| NFR-004 | Unsupported-question responses shall be deterministic in structure and clearly distinguish unsupported from grounded answers in regression tests. | Proposed |
| NFR-005 | Document-entity associations shall remain traceable for at least 90 days. | Proposed |

## Constraints
| ID | Constraint | Status |
| --- | --- | --- |
| C-001 | Routine Q&A must be grounded in portfolio-specific sources whenever such sources exist. | Accepted |
| C-002 | Documents are attached to explicit entities; the system must not treat all uploaded documents as globally applicable truth. | Accepted |
| C-003 | The PoC does not include enterprise document management or legal retention tooling. | Accepted |
| C-004 | Unsupported answers must fail visibly and route toward escalation or clarification rather than silent hallucination. | Accepted |
| C-005 | Grounded Q&A must preserve the same AI transparency expectations as other product outputs. | Accepted |

## Edge Cases
1. Two documents disagree on a property fact.
2. A question spans both document knowledge and thread-specific operational context.
3. An attachment is linked to the wrong entity and later corrected.
4. A routine question has no exact answer but partial relevant guidance exists.
5. A document is unavailable temporarily but its prior grounded answer remains in history.

## Dependencies
1. Entity, transparency, review, and audit specs.
2. Shared document and provenance plumbing.
3. Policy rules for disallowed answer types where relevant.

## Assumptions
1. Routine Q&A becomes trustworthy only when document provenance is visible.
2. Owners are willing to preload operational documents for the PoC.
3. Best-effort answering remains useful if clearly marked and escalated appropriately when grounding is absent.

## Success Criteria
1. Managers spend less time answering repetitive property questions manually.
2. End users receive answers that are visibly grounded in portfolio materials when available.
3. Unsupported questions surface as clear escalations rather than misleading confident answers.
4. Document grounding integrates naturally into the rest of the triage and transparency experience.
