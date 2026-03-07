---
work_package_id: WP03
title: Dataset Ingestion and Seed Pipeline
lane: "done"
dependencies:
- WP02
base_branch: 001-lette-ai-inbox-triage-mvp-WP02
base_commit: 8cee9ca1cf013a82d7403a3cb61a9eeced0eab67
created_at: '2026-03-07T15:43:48.046094+00:00'
subtasks:
- T011
- T012
- T013
- T014
- T015
phase: Phase 2 - Persistence and Domain Layer
assignee: ''
agent: Gemini
shell_pid: '69668'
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
- FR-005
- FR-015
- NFR-003
- C-001
- C-006
---

# Work Package Prompt: WP03 – Dataset Ingestion and Seed Pipeline

## Objectives & Success Criteria

- Turn `proptech-test-data.json` into the first real import path for the application.
- Normalize dataset records into canonical tables without one-off SQL or ad hoc scripts.
- Support repeatable import and test seeding for local development and integration tests.

## Context & Constraints

- Source docs:
  - `/home/maksym/Work/proj/lette_challenge/kitty-specs/001-lette-ai-inbox-triage-mvp/spec.md`
  - `/home/maksym/Work/proj/lette_challenge/kitty-specs/001-lette-ai-inbox-triage-mvp/data-model.md`
  - `/home/maksym/Work/proj/lette_challenge/kitty-specs/001-lette-ai-inbox-triage-mvp/quickstart.md`
- The importer must honor the provided dataset shape before any broader multi-channel design appears.
- Preserve audit-friendly raw payloads while still normalizing the primary tables.

## Implementation Command

```bash
source /home/maksym/Work/proj/lette_challenge/.venv/bin/activate && spec-kitty implement WP03 --base WP02
```

## Subtasks & Detailed Guidance

### Subtask T011 – Build the ingestion command and service entrypoint
- **Purpose**: Create a repeatable import path that developers and tests can invoke consistently.
- **Steps**:
  - Implement importer service(s) under `backend/app/ingest/`.
  - Expose a CLI or module entrypoint matching `quickstart.md`.
  - Make database/session ownership explicit.
- **Files**:
  - `backend/app/ingest/import_dataset.py`
  - supporting modules under `backend/app/ingest/`
- **Parallel?**: No.

### Subtask T012 – Normalize dataset records into canonical entities
- **Purpose**: Load the dataset into the canonical schema rather than treating JSON as runtime storage.
- **Steps**:
  - Map metadata sections into property/unit/actor/lease entities where available.
  - Map message records into threads, messages, and sender links.
  - Preserve thread order and timestamps.
- **Files**:
  - `backend/app/ingest/*.py`
  - repository usage in `backend/app/db/repositories/`
- **Parallel?**: No.

### Subtask T013 – Persist attachments and raw payload metadata
- **Purpose**: Preserve the source fidelity needed for auditability and future document work.
- **Steps**:
  - Store attachment metadata and raw payload JSON.
  - Create initial document rows or document placeholders when attachments exist.
- **Files**:
  - `backend/app/ingest/*.py`
  - `backend/app/db/models/document*.py` if refinement is needed
- **Parallel?**: No.

### Subtask T014 – Implement idempotent re-import logic
- **Purpose**: Prevent duplicate rows and make re-seeding practical.
- **Steps**:
  - Use stable external IDs for thread/message/property mappings.
  - Define upsert or dedupe behavior for reruns.
  - Ensure repeated imports do not explode core aggregates.
- **Files**:
  - `backend/app/ingest/*.py`
  - relevant repository helpers
- **Parallel?**: No.

### Subtask T015 – Create seed helpers and fixtures
- **Purpose**: Make imported data reusable for integration tests and local dev workflows.
- **Steps**:
  - Create fixture helpers that seed imported data into a test database.
  - Make the seeding path compatible with WP06 integration tests.
- **Files**:
  - `backend/tests/fixtures/*.py`
- **Parallel?**: Yes, once import contracts stabilize.

## Test Strategy

- Validate the importer against the real `proptech-test-data.json`.
- Prove repeated import does not create duplicate canonical records.
- Verify imported records are queryable through repository methods relevant to queue and detail flows.

## Risks & Mitigations

- **Risk**: Dataset-specific hacks leak into the whole domain model.
  - **Mitigation**: Isolate source parsing from canonical persistence.
- **Risk**: Duplicate actor or thread creation during reruns.
  - **Mitigation**: Use explicit external-ID and dedupe rules.

## Review Guidance

- Confirm the importer populates canonical tables rather than caching raw JSON blobs only.
- Confirm idempotency rules are explicit and testable.
- Confirm fixtures are reusable and not tightly coupled to one test module.

## Activity Log

- 2026-03-07T15:12:36Z – system – lane=planned – Prompt created.
- 2026-03-07T15:43:48Z – Gemini – shell_pid=69668 – lane=doing – Assigned agent via workflow command
- 2026-03-07T15:53:39Z – Gemini – shell_pid=69668 – lane=for_review – Ready for review: Implemented dataset ingestion pipeline, including importer logic, actor resolution, entity linking, and seed command. Successfully ingested 100 test emails.
- 2026-03-07T15:56:01Z – Gemini – shell_pid=69668 – lane=done – Done override: WP03 already merged into main
