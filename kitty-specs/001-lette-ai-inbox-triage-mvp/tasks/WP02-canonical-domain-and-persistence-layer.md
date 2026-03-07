---
work_package_id: WP02
title: Canonical Domain and Persistence Layer
lane: "done"
dependencies:
- WP01
base_branch: 001-lette-ai-inbox-triage-mvp-WP01
base_commit: b43ee708d7f0b2da74565fc780fe91a27cf6d032
created_at: '2026-03-07T15:34:18.866774+00:00'
subtasks:
- T006
- T007
- T008
- T009
- T010
phase: Phase 2 - Persistence and Domain Layer
assignee: ''
agent: Gemini
shell_pid: '63699'
review_status: "approved"
reviewed_by: "MRiabov"
review_feedback: ''
history:
- timestamp: '2026-03-07T15:12:36Z'
  lane: planned
  agent: system
  shell_pid: ''
  action: Prompt generated via /spec-kitty.tasks
requirement_refs:
- FR-002
- FR-003
- FR-004
- FR-015
- NFR-002
- NFR-005
- C-002
- C-003
---

# Work Package Prompt: WP02 – Canonical Domain and Persistence Layer

## Objectives & Success Criteria

- Establish the canonical schema for the foundation in PostgreSQL.
- Separate SQLAlchemy persistence from Pydantic transfer contracts.
- Provide repository interfaces and migrations that all downstream work can trust.
- Freeze the first durable domain vocabulary for actors, threads, cases, assessments, and overrides.

## Context & Constraints

- Source docs:
  - `/home/maksym/Work/proj/lette_challenge/kitty-specs/001-lette-ai-inbox-triage-mvp/plan.md`
  - `/home/maksym/Work/proj/lette_challenge/kitty-specs/001-lette-ai-inbox-triage-mvp/data-model.md`
  - `/home/maksym/Work/proj/lette_challenge/specs/desired-architecture.md`
- Hard rule: all structured boundaries use Pydantic; do not let repositories or APIs default to dict-shaped contracts.
- This WP is the schema contract for WP03, WP04, and WP05. Avoid speculative fields, but choose stable names now.

## Implementation Command

```bash
source /home/maksym/Work/proj/lette_challenge/.venv/bin/activate && spec-kitty implement WP02 --base WP01
```

## Subtasks & Detailed Guidance

### Subtask T006 – Define enums, identifiers, and value objects
- **Purpose**: Create a stable domain vocabulary shared across persistence, API, and workflow layers.
- **Steps**:
  - Implement enums for actor type, urgency, case status, action status, and other canonical values.
  - Add shared identifiers or value-object helpers in `backend/app/domain/`.
- **Files**:
  - `backend/app/domain/enums.py`
  - `backend/app/domain/value_objects.py`
- **Parallel?**: No.
- **Notes**: Align names with `data-model.md` and existing specs.

### Subtask T007 – Implement SQLAlchemy base, session, and ORM models
- **Purpose**: Create the durable system of record for the application foundation.
- **Steps**:
  - Implement SQLAlchemy declarative base and session management.
  - Create ORM models for property, unit, actor, lease, message, thread, case, document, assessment, evidence, recommended action, override, and audit event.
- **Files**:
  - `backend/app/db/base.py`
  - `backend/app/db/session.py`
  - `backend/app/db/models/*.py`
- **Parallel?**: No.
- **Notes**: Keep relationships explicit and avoid leaking API concerns into ORM definitions.

### Subtask T008 – Create Alembic baseline migration
- **Purpose**: Make schema creation reproducible and versioned.
- **Steps**:
  - Configure Alembic for the backend package.
  - Generate or hand-author the baseline migration for the canonical schema.
  - Ensure a clean database can migrate from zero to head.
- **Files**:
  - `alembic.ini` or project-equivalent config
  - `backend/app/db/migrations/...`
- **Parallel?**: No.
- **Notes**: Prefer explicit migration content over opaque autogeneration if the generated output is unclear.

### Subtask T009 – Implement repositories and transaction boundaries
- **Purpose**: Prevent route handlers and workflows from coupling directly to ORM internals.
- **Steps**:
  - Implement repository modules for the main aggregates.
  - Define transaction/session ownership patterns.
  - Add common query methods needed by ingestion, triage, queue, and override flows.
- **Files**:
  - `backend/app/db/repositories/*.py`
- **Parallel?**: No.
- **Notes**: Repository outputs must be stable enough for WP04 and WP05 to consume immediately.

### Subtask T010 – Implement hard Pydantic schemas
- **Purpose**: Enforce strict typed contracts across API and workflow boundaries from the start.
- **Steps**:
  - Implement shared Pydantic models for identifiers, summaries, and enum-backed value types.
  - Implement API-facing request/response models and workflow-facing transfer objects.
  - Keep these separate from ORM models.
- **Files**:
  - `backend/app/schemas/shared/*.py`
  - `backend/app/schemas/api/*.py`
  - `backend/app/schemas/workflow/*.py`
- **Parallel?**: Yes, after T006 stabilizes canonical names.
- **Notes**: This subtask should make it difficult for later WPs to slip back into dict-based contracts.

## Test Strategy

- Validate that migrations apply on a clean DB.
- Add persistence-level smoke coverage proving model creation and repository access work against PostgreSQL.
- Add schema validation checks where invalid payloads should fail fast.

## Risks & Mitigations

- **Risk**: Domain names drift between ORM and API layers.
  - **Mitigation**: Anchor both layers directly to `data-model.md`.
- **Risk**: Repositories become a second domain model.
  - **Mitigation**: Keep repository APIs thin and aggregate-oriented.

## Review Guidance

- Confirm ORM and Pydantic models are distinct.
- Confirm Alembic is actually wired and not just listed as a dependency.
- Confirm enum/value naming matches the feature specs and architecture doc.

## Activity Log

- 2026-03-07T15:12:36Z – system – lane=planned – Prompt created.
- 2026-03-07T15:34:19Z – Gemini – shell_pid=63699 – lane=doing – Assigned agent via workflow command
- 2026-03-07T15:41:10Z – Gemini – shell_pid=63699 – lane=for_review – Ready for review: Implemented canonical domain model, persistence layer with SQLAlchemy, Alembic migrations, repositories, and Pydantic schemas.
- 2026-03-07T15:55:57Z – Gemini – shell_pid=63699 – lane=done – Done override: WP02 already merged into main
