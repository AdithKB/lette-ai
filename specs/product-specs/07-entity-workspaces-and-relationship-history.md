# Spec 07: Entity Workspaces and Relationship History

## Intent Summary
This specification defines the dedicated workspaces for tenants, landlords, contractors, properties, units, and leases. These pages exist because property managers often navigate by entity first and issue second.

The product should not trap users inside inbox-centric thinking. Entity pages are where long-lived operational memory becomes usable.

## Problem Statement
A property manager often starts with a person, property, or unit rather than with a fresh inbound message. They may want to understand all recent complaints for a unit, every open issue involving a contractor, or what promises have been made to a landlord. If that context only exists inside individual threads, the product cannot support real investigation.

Contractors are especially important. They are operational participants with history, contact patterns, and linked work, even if automated dispatch is not part of the first PoC.

## Scope
### In Scope
1. Dedicated entity pages for tenant, landlord, contractor, property, unit, and lease.
2. Relationship history across communication, cases, notes, documents, and key facts.
3. Linked-case and linked-thread navigation from each entity.
4. Contractor-first treatment as a full entity type rather than an attachment to maintenance notes.
5. Snapshot summaries showing open issues, recent history, and important context.

### Out of Scope
1. Full CRUD-heavy back-office data administration.
2. Accounting ledgers and leasing lifecycle management.
3. Advanced graph exploration beyond the named entity workspaces.
4. Automated contractor dispatch workflows.

## Users and Actors
1. Property manager investigating a person, unit, or property.
2. Team lead reviewing entity-specific operational history.
3. Reviewer validating whether a message linked to the right entity.
4. Operations owner maintaining portfolio knowledge.

## Key Entities
1. Tenant page.
2. Landlord page.
3. Contractor page.
4. Property page.
5. Unit page.
6. Lease page.
7. Relationship link.
8. Entity fact.
9. Linked case list.
10. Linked document list.

## Workflow Model
1. The manager navigates from queue or workspace into an entity page.
2. The entity page loads the current snapshot, key facts, open cases, recent communications, documents, and notable history.
3. The manager inspects related properties, units, leases, people, organizations, and contractors from that page.
4. The manager jumps from entity history back into the relevant case or thread.
5. Entity-level notes or corrections influence future triage and linking behavior where appropriate.

## Page Rules
1. Every entity page must answer "who or what is this," "what is active now," and "what matters historically".
2. Relationship history must be explicit. For example, a tenant page should show linked unit and lease context, not only messages.
3. Contractor pages must show linked jobs or issues, participating properties, and communication history.
4. Entity pages must surface unresolved ambiguities or stale facts visibly.
5. Important historical facts should be attributable to messages, documents, or human updates.

## User Scenarios and Testing
### Primary Scenarios
1. A manager opens a tenant page and sees current unit, lease dates, open cases, recent complaints, and referenced documents in one view.
2. A manager opens a contractor page and sees all recent jobs, linked properties, performance history, and current unresolved cases involving that contractor.
3. A reviewer lands on a property page and confirms whether multiple complaints are concentrated in one unit.
4. A landlord page shows open owner-facing issues, recent communication, and attached portfolio documents relevant to that owner.

### Acceptance Scenarios
1. Given a tenant linked to a unit and lease, when the entity page opens, then those relationships and active cases are visible without additional navigation.
2. Given a contractor participating in several maintenance cases, when the contractor page opens, then the case list is complete and navigable.
3. Given a stale or ambiguous entity fact, when the page renders, then the uncertainty is visible rather than silently flattened.
4. Given navigation from entity page to case and back, when the user returns, then the entity context remains intact.

## Functional Requirements
| ID | Requirement | Status |
| --- | --- | --- |
| FR-001 | The product shall provide dedicated workspaces for tenant, landlord, contractor, property, unit, and lease entities. | Proposed |
| FR-002 | Each entity workspace shall display active cases, recent communication, linked documents, and relevant relationship context. | Proposed |
| FR-003 | Property and unit pages shall expose history of linked issues and participating actors. | Proposed |
| FR-004 | Tenant and landlord pages shall expose communication history, linked leases, and open obligations or issues relevant to that relationship. | Proposed |
| FR-005 | Contractor pages shall expose contractor-specific context including communication history, linked jobs or issues, and participating properties. | Proposed |
| FR-006 | Entity workspaces shall support navigation to linked cases, threads, documents, and related entities. | Proposed |
| FR-007 | The product shall expose visible uncertainty when entity facts or relationships are incomplete, stale, or disputed. | Proposed |
| FR-008 | Human-updated entity notes or corrections shall be visible in the relevant entity workspace. | Proposed |
| FR-009 | Entity workspaces shall present concise snapshot summaries suitable for investigation entry points. | Proposed |
| FR-010 | Entity workspaces shall use the same canonical history and identifiers as queue, thread, and audit surfaces. | Proposed |

## Non-Functional Requirements
| ID | Requirement | Status |
| --- | --- | --- |
| NFR-001 | Entity workspace load for an entity with up to 100 linked cases shall complete within 4 seconds in the PoC environment. | Proposed |
| NFR-002 | Open-case counts and recent-history modules shall refresh within 30 seconds of underlying case changes. | Proposed |
| NFR-003 | Relationship summaries shown on entity pages shall be deterministic for unchanged underlying links in regression tests. | Proposed |
| NFR-004 | Every entity fact displayed as authoritative shall have at least one traceable source or human-maintained origin marker. | Proposed |
| NFR-005 | Navigation from thread or queue to entity pages and back shall preserve local user context in 100 percent of tested flows. | Proposed |

## Constraints
| ID | Constraint | Status |
| --- | --- | --- |
| C-001 | Entity-centric navigation is a core product behavior, not optional decoration around the inbox. | Accepted |
| C-002 | Contractors must be first-class entities because contractor communication is operationally central in the PoC. | Accepted |
| C-003 | The PoC does not include full administrative master-data tooling, so entity pages focus on operational use, not exhaustive back-office editing. | Accepted |
| C-004 | Entity pages must reveal uncertainty and provenance because incorrect relationships corrupt later AI behavior. | Accepted |
| C-005 | Entity workspaces must reuse shared case and thread plumbing rather than creating isolated histories. | Accepted |

## Edge Cases
1. One person is both landlord and contractor in different contexts.
2. A unit changes tenants while historical complaints still matter.
3. A contractor has several contacts and one shared company record.
4. A property-level complaint cannot yet be pinned to a specific unit.
5. A lease has ended but remains relevant to an active dispute.

## Dependencies
1. Actor, thread, case, document, and audit specs.
2. Shared relationship and provenance plumbing.
3. Review flows for correcting bad links.

## Assumptions
1. Investigation speed improves when users can start from entities, not only from queue items.
2. Contractor history becomes valuable before automated dispatch exists.
3. Entity pages should prefer operational relevance over encyclopedic completeness.

## Success Criteria
1. Managers can investigate any major entity without reconstructing context manually from multiple cases.
2. Contractor communication stops being hidden inside generic maintenance history.
3. Entity pages become reliable jumping-off points for triage, review, and handoff work.
4. Relationship history remains consistent with the rest of the product surfaces.
