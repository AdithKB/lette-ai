# Spec 11: SOPs, Policy, and Portfolio Configuration

## Intent Summary
This specification defines how portfolio-specific SOPs, templates, escalation rules, SLAs, and autonomy settings shape the system’s recommendations and allowed behaviors.

Property operations are repetitive and policy-driven. If the AI cannot incorporate local rules, it will feel generic and unsafe even when the language quality is high.

## Problem Statement
Different portfolios handle urgency, escalation, approval, communication tone, and operational playbooks differently. A burst pipe, arrears message, or landlord complaint does not trigger the same expected behavior everywhere. The system needs explicit portfolio-level configuration and SOP encoding so recommendations reflect local operating rules instead of one global default.

## Scope
### In Scope
1. Portfolio- or property-level SOP definitions.
2. Response templates and playbooks linked to issue categories or events.
3. Configurable urgency thresholds, SLA expectations, and escalation chains.
4. Configurable AI autonomy and required human approval levels.
5. Policy checks that influence recommendations and review triggers.

### Out of Scope
1. Full policy authoring suites with versioned legal workflow.
2. Enterprise organization management.
3. Automated notification or escalation delivery.
4. Complex per-user permissions.

## Users and Actors
1. Operations owner configuring portfolio rules.
2. Property manager consuming rule-aware recommendations.
3. Reviewer validating that policy warnings are sensible.
4. AI system applying SOP and autonomy constraints at runtime.

## Key Entities
1. Portfolio configuration.
2. SOP.
3. Template.
4. Playbook step set.
5. SLA rule.
6. Escalation chain.
7. Autonomy level.
8. Policy warning.
9. Rule provenance.

## Workflow Model
1. An owner defines or updates portfolio rules, SOPs, templates, and autonomy settings.
2. The system links these rules to relevant issue categories, properties, or event types.
3. During triage, the system consults the relevant configuration before finalizing recommendations.
4. If a recommendation conflicts with policy or exceeds allowed autonomy, the system emits a visible warning or review requirement.
5. Managers see both the recommendation and the governing policy context that shaped it.

## Policy Rules
1. Policy configuration is portfolio-aware and may vary by property or client.
2. SOPs and templates should guide recommendations, not hide them.
3. Autonomy settings must be explicit about what AI may suggest, draft, or require approval for.
4. Policy warnings should explain which rule was triggered.
5. SLA and escalation rules should influence queue priority and due-target suggestions.

## User Scenarios and Testing
### Primary Scenarios
1. One portfolio requires owner approval before any sensitive landlord response; the system marks such recommendations review-required automatically.
2. A maintenance emergency follows a defined playbook that recommends immediate dispatch, tenant acknowledgment, and owner escalation.
3. A rent arrears issue uses a specific tone template and SLA window configured for that property group.
4. A portfolio sets low AI autonomy for external responses but allows AI to recommend internal follow-up freely.

### Acceptance Scenarios
1. Given a case governed by a portfolio SOP, when triage runs, then the recommended action references the relevant playbook or template context.
2. Given a recommendation that violates configured autonomy, when the system evaluates it, then review-required state and a policy warning appear.
3. Given different SLA targets for two portfolios, when similar cases are created, then due-target guidance reflects the correct portfolio rule.
4. Given a policy warning, when the manager inspects details, then the triggering rule is visible.

## Functional Requirements
| ID | Requirement | Status |
| --- | --- | --- |
| FR-001 | The product shall support portfolio- and property-level configuration for SOPs, templates, SLAs, escalation rules, and communication constraints. | Proposed |
| FR-002 | The product shall associate SOPs and templates with issue categories or operational events. | Proposed |
| FR-003 | The product shall apply relevant policy configuration during recommendation generation and review routing. | Proposed |
| FR-004 | The product shall support configurable AI autonomy levels that determine when human approval is required. | Proposed |
| FR-005 | The product shall emit visible policy warnings when a recommendation conflicts with configured rules or exceeds allowed autonomy. | Proposed |
| FR-006 | The product shall expose the rule or SOP context that influenced a recommendation or warning. | Proposed |
| FR-007 | SLA and escalation configuration shall influence due-target guidance and queue prioritization. | Proposed |
| FR-008 | The product shall support portfolio-specific communication templates for common issue categories. | Proposed |
| FR-009 | Human updates to portfolio configuration shall affect subsequent triage and recommendation runs. | Proposed |
| FR-010 | The product shall preserve historical association between a generated output and the policy configuration that was in force when it was generated. | Proposed |

## Non-Functional Requirements
| ID | Requirement | Status |
| --- | --- | --- |
| NFR-001 | Policy and autonomy changes shall become effective for new triage runs within 5 minutes in the PoC environment. | Proposed |
| NFR-002 | Every policy warning shall identify the triggering rule or configuration source. | Proposed |
| NFR-003 | Equivalent inputs under unchanged configuration shall produce deterministic policy-warning and autonomy-routing outcomes in regression tests. | Proposed |
| NFR-004 | The system shall retain historical rule provenance for generated outputs for at least 90 days. | Proposed |
| NFR-005 | Rule evaluation shall not add more than 2 seconds to 95 percent of triage requests. | Proposed |

## Constraints
| ID | Constraint | Status |
| --- | --- | --- |
| C-001 | Portfolio behavior is configurable because one global operating policy is insufficient for real property operations. | Accepted |
| C-002 | The PoC supports human-in-the-loop gating rather than full AI autonomy. | Accepted |
| C-003 | Policy warnings must be explainable enough for operators to understand what rule was triggered. | Accepted |
| C-004 | The system does not include a full enterprise policy-management suite in this phase. | Accepted |
| C-005 | Queue, review, and recommendation behavior must all draw from the same policy source of truth. | Accepted |

## Edge Cases
1. Two overlapping rules apply to the same case.
2. A property-specific rule overrides a broader portfolio default.
3. An SOP template is outdated but still attached to a case type.
4. A recommendation is operationally sensible but prohibited by current autonomy settings.
5. Policy changes occur while a case is already in progress.

## Dependencies
1. Triage, review, queue, and audit specs.
2. Shared configuration and provenance plumbing.
3. Document grounding for policy materials where applicable.

## Assumptions
1. Operations owners can articulate a workable first set of SOPs and autonomy rules for the PoC.
2. Managers need to see that recommendations are shaped by local rules, not generic AI judgment alone.
3. Policy provenance matters for later audit and trust discussions.

## Success Criteria
1. Recommendations differ appropriately by portfolio or property when policies differ.
2. Managers can see why a policy warning or review gate exists.
3. AI autonomy behaves as configured rather than as an implicit model-side convention.
4. SOPs and templates make common operational workflows more consistent and reviewable.
