# Spec 02: Actor Resolution and Entity Linking

## Intent Summary
This specification defines how Lette AI resolves who a message is from, what role that sender plays in the property relationship graph, and how the message links to known people, organizations, properties, units, and leases.

Actor resolution is not a cosmetic classification step. It determines whether a message is urgent, what policies apply, which case should own it, and what the system is allowed to recommend next.

## Problem Statement
Inbound communication often arrives with inconsistent names, partial phone numbers, aliases, contractor business names, forwarding addresses, or no useful metadata at all. Property managers still need the system to answer basic operational questions such as whether the sender is a tenant for unit 4B, a landlord asking for status, or a contractor tied to an existing job.

If sender resolution is weak, the rest of the product fails in ways that are hard to detect: urgency is mis-scored, cases are merged incorrectly, documents are grounded against the wrong entity, and outbound suggestions become unsafe.

## Scope
### In Scope
1. Resolve likely sender identity from inbound hints and known entity records.
2. Classify sender role relative to the portfolio and relevant property context.
3. Link messages to person, organization, property, unit, and lease entities where evidence supports it.
4. Produce confidence scores and visible ambiguity states.
5. Preserve alternate candidate matches for review flows.
6. Support unknown or unresolved senders without blocking message intake.

### Out of Scope
1. Production-grade identity verification or anti-impersonation controls.
2. External CRM synchronization.
3. Automated merging of master data records without review.
4. Legal identity assurance beyond operational matching for the PoC.

## Users and Actors
1. Property manager, who needs to know who is speaking and what relationship they have to the property.
2. Reviewer, who resolves ambiguous identity matches.
3. AI triage pipeline, which consumes actor role and entity links.
4. Operations owner, who maintains the canonical portfolio entities.

## Key Entities
1. Person entity.
2. Organization entity.
3. Actor role assignment.
4. Property entity.
5. Unit entity.
6. Lease or tenancy entity.
7. Identity evidence item, such as phone, email, signature, unit mention, or prior thread match.
8. Candidate match set.
9. Resolution decision.

## Workflow Model
1. The system receives a canonical message and extracts sender clues from structured and unstructured fields.
2. It compares those clues against known people, organizations, properties, units, and prior threads.
3. It builds a ranked candidate set with evidence for each candidate.
4. It assigns a provisional sender role and linked entities when confidence exceeds configured thresholds.
5. It records ambiguity when several candidates remain plausible.
6. It falls back to an explicit `unknown` actor state when evidence is insufficient.
7. Any review correction becomes a durable resolution decision that later messages can reuse.

## Resolution Rules
1. Person and organization resolution are separate decisions; a contractor message may map to both an individual contact and a contractor company.
2. Role classification is contextual; one person may be a tenant at one property and a contractor for another.
3. Entity linkage must preserve evidence trails rather than collapsing to one opaque confidence number.
4. Unknown is a valid state and must be visible across the UI.
5. Human corrections override prior automated linkage for future matching unless later changed deliberately.

## User Scenarios and Testing
### Primary Scenarios
1. A message from `john.smith@gmail.com` links to a known tenant, their lease, and unit because the address and body content align with existing records.
2. A contractor texts from a new phone number but mentions an active job and property address; the system links the contractor organization with medium confidence and flags the person record as unresolved.
3. A landlord forwards a tenant complaint from a personal email; the system identifies the forwarding sender separately from the underlying tenant issue and does not misclassify the landlord as the complaining tenant.
4. A message contains too little identity evidence; the system keeps the sender as `unknown` and routes the ambiguity into review.

### Acceptance Scenarios
1. Given a unique matching email and property relationship, when actor resolution runs, then the message links to the correct person and role with visible evidence.
2. Given conflicting evidence across two tenant records, when no candidate clears the confidence threshold, then the message remains unresolved and enters review.
3. Given a human reviewer correction, when future messages from the same stable sender identifier arrive, then the corrected mapping is reused.
4. Given no known match, when the system classifies the message, then `unknown` remains a first-class actor result rather than a silent failure.

## Functional Requirements
| ID | Requirement | Status |
| --- | --- | --- |
| FR-001 | The system shall resolve sender identity against known people and organizations using available sender hints and message evidence. | Proposed |
| FR-002 | The system shall classify sender role using the supported categories tenant, landlord, contractor, prospect, internal staff, legal or regulator, and unknown. | Proposed |
| FR-003 | The system shall support contextual role assignment so the same person may hold different roles across different properties or relationships. | Proposed |
| FR-004 | The system shall link messages to property, unit, and lease entities when sufficient evidence exists. | Proposed |
| FR-005 | The system shall produce a ranked candidate set and store the evidence supporting each candidate. | Proposed |
| FR-006 | The system shall emit a visible ambiguity state when more than one materially plausible match remains. | Proposed |
| FR-007 | The system shall preserve `unknown` as a valid operational outcome when no confident match exists. | Proposed |
| FR-008 | The system shall allow reviewers to confirm, change, or reject automated actor and entity links. | Proposed |
| FR-009 | The system shall reuse confirmed human corrections for subsequent matching against stable sender identifiers. | Proposed |
| FR-010 | The system shall expose actor-resolution confidence and evidence to triage, review, and UI surfaces. | Proposed |

## Non-Functional Requirements
| ID | Requirement | Status |
| --- | --- | --- |
| NFR-001 | Actor resolution shall return a structured result for 95 percent of canonical messages within 5 seconds of intake completion in the PoC environment. | Proposed |
| NFR-002 | Resolution outputs shall include at least one explicit evidence item for every non-unknown match result. | Proposed |
| NFR-003 | Human reviewer corrections shall become visible to subsequent matching decisions within 1 minute. | Proposed |
| NFR-004 | The system shall retain candidate-match evidence for at least 90 days for audit and debugging. | Proposed |
| NFR-005 | Equivalent inputs against unchanged entity data shall produce deterministic ranking order in automated test runs. | Proposed |

## Constraints
| ID | Constraint | Status |
| --- | --- | --- |
| C-001 | The product must support unresolved senders without blocking the larger triage workflow. | Accepted |
| C-002 | The PoC does not require production-grade identity proofing or impersonation defense. | Accepted |
| C-003 | Role classification must remain explainable and reviewable because it drives urgency, policy, and routing decisions. | Accepted |
| C-004 | The model may use historical thread and entity context, but final outputs must still expose the evidence basis for the link. | Accepted |
| C-005 | Automated entity linking must not mutate master entity records invisibly. | Accepted |

## Edge Cases
1. A tenant writes from a partner's phone while referencing their own unit and lease.
2. A contractor company shares one general email address across several staff members.
3. A prospect later becomes a tenant, causing historical messages to span two lifecycle roles.
4. Two tenants at the same property share a surname and partial contact details.
5. A property manager forwards or pastes a tenant message into the system manually.

## Dependencies
1. Canonical message records from Spec 01.
2. Portfolio entity records maintained elsewhere in the product.
3. Review-control flows defined in the human-control specification.

## Assumptions
1. The product maintains canonical person, organization, property, unit, and lease entities before large-scale automated triage is useful.
2. The sender evidence extracted from a message can be persisted independently of the final matching result.
3. Manual corrections are treated as product truth unless deliberately superseded.

## Success Criteria
1. Property managers can tell who a message most likely came from and why.
2. Ambiguous identity cases surface visibly instead of producing silent mislinks.
3. Downstream triage and UI specs can consume actor role and entity links without rebuilding matching logic locally.
4. Integration tests cover unknown, ambiguous, corrected, and high-confidence identity paths.
