# Lette AI Product Spec Set

## Purpose
This directory contains the broader feature-spec split for the Lette AI PoC. The prior `spec-packages.md` split decomposed the product into many narrow capability bullets. These documents regroup the product into operationally coherent work surfaces that can still be implemented in parallel.

## Spec List
1. `01-inbound-message-intake.md`
2. `02-actor-resolution-and-entity-linking.md`
3. `03-thread-memory-and-case-assembly.md`
4. `04-triage-assessment-and-recommended-actions.md`
5. `05-manager-priority-queue-and-dashboard.md`
6. `06-thread-workspace-and-context-timeline.md`
7. `07-entity-workspaces-and-relationship-history.md`
8. `08-exception-review-and-human-controls.md`
9. `09-ai-transparency-and-evidence-experience.md`
10. `10-document-grounding-and-routine-qa.md`
11. `11-sops-policy-and-portfolio-configuration.md`
12. `12-collaboration-audit-observability-and-metrics.md`

## Grouping Logic
1. Specs 01-04 define the canonical intake and AI decision backbone.
2. Specs 05-07 define the manager-facing workflow and investigation surfaces.
3. Specs 08-11 define trust, policy, control, and grounded answer behavior.
4. Spec 12 defines the cross-cutting operational plumbing that keeps the rest of the product usable and debuggable.

## Notes
1. These specifications follow the repository style rule of being explicit about plumbing and behavioral boundaries.
2. Each document keeps functional, non-functional, and constraint requirements separate.
3. The documents are intended to be implementation inputs, not marketing summaries.
