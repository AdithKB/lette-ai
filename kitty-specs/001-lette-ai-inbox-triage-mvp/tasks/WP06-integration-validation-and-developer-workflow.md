---
work_package_id: WP06
title: Integration Validation and Developer Workflow
lane: "for_review"
dependencies:
- WP01
- WP02
- WP03
- WP04
- WP05
base_branch: 001-lette-ai-inbox-triage-mvp-WP05
base_commit: 577f30e47d57c277ae2c332542c8a8be04d97192
created_at: '2026-03-07T16:07:13.154980+00:00'
subtasks:
- T028
- T029
- T030
- T031
- T032
- T033
phase: Phase 5 - Integration Test Coverage and Developer Workflow
assignee: ''
agent: GeminiCLI
shell_pid: '86699'
review_status: ''
reviewed_by: ''
review_feedback: ''
history:
- timestamp: '2026-03-07T15:12:36Z'
  lane: planned
  agent: system
  shell_pid: ''
  action: Prompt generated via /spec-kitty.tasks
requirement_refs:
- FR-014
- FR-015
- NFR-001
- NFR-003
- NFR-004
- NFR-005
- NFR-006
- C-006
---

# Work Package Prompt: WP06 – Integration Validation and Developer Workflow

## Objectives & Success Criteria

- Lock the foundation behind integration tests that exercise the composed system.
- Validate developer onboarding paths and quickstart instructions.
- Make the stack reliable enough that parallel implementation can proceed with confidence.

## Context & Constraints

- Source docs:
  - `/home/maksym/Work/proj/lette_challenge/kitty-specs/001-lette-ai-inbox-triage-mvp/quickstart.md`
  - `/home/maksym/Work/proj/lette_challenge/kitty-specs/001-lette-ai-inbox-triage-mvp/plan.md`
  - `/home/maksym/Work/proj/lette_challenge/kitty-specs/001-lette-ai-inbox-triage-mvp/spec.md`
- Integration tests are explicitly required by the architecture and the feature spec.
- Prefer system-level validation over proliferating small unit tests.
- If external tracing/model components need test doubles, keep them explicit and controlled.

## Implementation Command

```bash
source /home/maksym/Work/proj/lette_challenge/.venv/bin/activate && spec-kitty implement WP06 --base WP05
```

## Subtasks & Detailed Guidance

### Subtask T028 – Build pytest integration fixtures
- **Purpose**: Provide deterministic test infrastructure for the composed application.
- **Steps**:
  - Add database lifecycle fixtures.
  - Add app/client fixtures.
  - Add seeded data loaders wired to the ingestion path.
- **Files**:
  - `backend/tests/conftest.py`
  - `backend/tests/fixtures/*.py`
- **Parallel?**: No.

### Subtask T029 – Test service boot and ingestion
- **Purpose**: Validate the first-run developer path and importer behavior.
- **Steps**:
  - Add integration tests for startup, migration-ready state, health/readiness, and dataset import.
- **Files**:
  - `backend/tests/integration/test_startup.py`
  - `backend/tests/integration/test_ingestion.py`
- **Parallel?**: No.

### Subtask T030 – Test queue and detail endpoints
- **Purpose**: Protect the frontend-facing API surface from regression.
- **Steps**:
  - Add coverage for queue, case detail, thread detail, entity detail, and document detail routes.
- **Files**:
  - `backend/tests/integration/test_queue.py`
  - `backend/tests/integration/test_details.py`
- **Parallel?**: No.

### Subtask T031 – Test workflow execution and trace plumbing
- **Purpose**: Verify the AI workflow path is real and observable.
- **Steps**:
  - Add tests for triage trigger behavior, persisted assessments, and trace identifier plumbing.
  - Use explicit test strategy for model provider interactions if live model access is not appropriate in test runs.
- **Files**:
  - `backend/tests/integration/test_triage_workflow.py`
- **Parallel?**: No.

### Subtask T032 – Test status, override, and audit flows
- **Purpose**: Protect the human review loop and traceability requirements.
- **Steps**:
  - Add integration coverage for status updates, override creation, and audit retrieval.
- **Files**:
  - `backend/tests/integration/test_review_flows.py`
- **Parallel?**: No.

### Subtask T033 – Validate quickstart and CI-ready commands
- **Purpose**: Keep documentation and developer workflow honest.
- **Steps**:
  - Validate `quickstart.md` commands against the implemented stack.
  - Add or refine the canonical test/run commands the team and CI should use.
- **Files**:
  - `kitty-specs/001-lette-ai-inbox-triage-mvp/quickstart.md`
  - CI or scripts files if introduced
- **Parallel?**: No.

## Test Strategy

- The WP itself is the integration-test package.
- At minimum, ensure these commands become valid and documented:
  - `docker compose up -d`
  - `alembic upgrade head`
  - `pytest backend/tests/integration -q`

## Risks & Mitigations

- **Risk**: Integration tests become flaky due to poor fixture isolation.
  - **Mitigation**: Centralize DB/session lifecycle in fixtures and reset state predictably.
- **Risk**: Quickstart becomes stale immediately.
  - **Mitigation**: Validate docs against the same commands used by tests and local runbooks.

## Review Guidance

- Confirm tests cross real HTTP and DB boundaries.
- Confirm no critical flow is covered only by unit tests.
- Confirm quickstart reflects the implemented commands exactly.

## Activity Log

- 2026-03-07T15:12:36Z – system – lane=planned – Prompt created.
- 2026-03-07T16:07:13Z – GeminiCLI – shell_pid=86699 – lane=doing – Assigned agent via workflow command
- 2026-03-07T16:10:04Z – GeminiCLI – shell_pid=86699 – lane=for_review – Ready for review: Integration test suite complete (20 tests) and quickstart validated.
