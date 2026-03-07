# Lette AI Spec Packages (Broader Product Split)

## Scope of this Document
This document replaces the earlier narrow capability split with a broader package map aligned to the standalone specifications in `specs/product-specs/`.

The goal is still parallel implementation with low conflict, but the packages now follow coherent product surfaces instead of atomized subfeatures.

## Why the Previous Split Was Too Narrow
The earlier package plan separated many tightly coupled behaviors into small items such as queue sorting, dashboard polish, evidence visibility, and audit trail. That decomposition was useful as a checklist, but it is too narrow as a specification boundary because:

1. It splits single user workflows across several documents.
2. It hides the shared plumbing between recommendation generation, review, and UI explanation.
3. It encourages partial implementation of surfaces that only make sense as a whole.
4. It makes parallel work look cleaner on paper than it will be in code.

## New Package Set
### Package A: Intake, Identity, and Case Formation
Documents:
1. `specs/product-specs/01-inbound-message-intake.md`
2. `specs/product-specs/02-actor-resolution-and-entity-linking.md`
3. `specs/product-specs/03-thread-memory-and-case-assembly.md`

Purpose:
Create canonical records, resolve actors and relationships, and assemble operational cases with durable history.

### Package B: Triage Intelligence
Documents:
1. `specs/product-specs/04-triage-assessment-and-recommended-actions.md`

Purpose:
Turn case context into structured understanding, urgency, risk, contradictions, missing-information outputs, and recommended actions.

### Package C: Manager Workflow Surfaces
Documents:
1. `specs/product-specs/05-manager-priority-queue-and-dashboard.md`
2. `specs/product-specs/06-thread-workspace-and-context-timeline.md`
3. `specs/product-specs/07-entity-workspaces-and-relationship-history.md`

Purpose:
Give property managers polished surfaces for triage, investigation, navigation, and daily work execution.

### Package D: Trust and Control Surfaces
Documents:
1. `specs/product-specs/08-exception-review-and-human-controls.md`
2. `specs/product-specs/09-ai-transparency-and-evidence-experience.md`

Purpose:
Make uncertainty, provenance, and human judgment visible and operational.

### Package E: Knowledge and Rule Systems
Documents:
1. `specs/product-specs/10-document-grounding-and-routine-qa.md`
2. `specs/product-specs/11-sops-policy-and-portfolio-configuration.md`

Purpose:
Ground answers and recommendations in documents, SOPs, SLA rules, and autonomy settings.

### Package F: Operational Backbone
Documents:
1. `specs/product-specs/12-collaboration-audit-observability-and-metrics.md`

Purpose:
Provide assignment, auditability, developer observability, and outcome measurement for the whole product.

## Recommended Implementation Waves
### Wave 1
1. Package A
2. Package B
3. Package C core queue and workspace behavior
4. Package D review visibility needed for unsafe or ambiguous outputs

Wave 1 produces a usable manager triage loop.

### Wave 2
1. Remaining Package C entity-centric investigation behavior
2. Package E knowledge grounding and policy controls
3. Package F audit and observability hardening

Wave 2 produces a strong PoC with grounded answers and operational governance.

### Wave 3
1. Outcome tuning, quality refinement, and policy-depth improvements inside the same document set

Wave 3 should refine the existing specs rather than splinter them into more micro-specs.

## Conflict Boundaries
1. Package A owns canonical message, actor, thread, and case records.
2. Package B owns assessment semantics and recommendation outputs.
3. Package C owns manager-facing presentation and navigation behavior.
4. Package D owns review state, provenance display, and active-versus-original output behavior.
5. Package E owns document-grounded answer behavior and policy-rule influence.
6. Package F owns shared event history, assignment, and metrics plumbing.

## Notes
1. These packages are broader on purpose. Each is large enough to define coherent plumbing.
2. The detailed feature requirements now live in the dedicated documents under `specs/product-specs/`.
3. Future refinement should deepen these documents before creating new top-level spec fragments.
