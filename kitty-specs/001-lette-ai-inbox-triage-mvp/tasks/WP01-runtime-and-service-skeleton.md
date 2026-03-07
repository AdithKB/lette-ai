---
work_package_id: WP01
title: Runtime and Service Skeleton
lane: "done"
dependencies: []
base_branch: main
base_commit: aa9028546040144f6134d4e315fe3cb6ebb60c9a
created_at: '2026-03-07T15:22:18.626512+00:00'
subtasks:
- T001
- T002
- T003
- T004
- T005
phase: Phase 1 - Repository and Runtime Skeleton
assignee: ''
agent: codex
shell_pid: '60206'
review_status: "approved"
reviewed_by: "MRiabov"
review_feedback: feedback://001-lette-ai-inbox-triage-mvp/WP01/20260307T152817Z-069d7b7a.md
history:
- timestamp: '2026-03-07T15:12:36Z'
  lane: planned
  agent: system
  shell_pid: ''
  action: Prompt generated via /spec-kitty.tasks
requirement_refs:
- FR-001
- FR-013
- NFR-001
- NFR-002
- C-004
---

# Work Package Prompt: WP01 – Runtime and Service Skeleton

## Objectives & Success Criteria

- Create the first runnable backend skeleton under `backend/`.
- Make local startup deterministic with Docker Compose and a backend Dockerfile.
- Expose typed health and readiness endpoints through FastAPI.
- Leave behind a stable runtime layout that downstream work packages can extend without reshaping directories or config patterns.

## Context & Constraints

- Source docs:
  - `/home/maksym/Work/proj/lette_challenge/kitty-specs/001-lette-ai-inbox-triage-mvp/spec.md`
  - `/home/maksym/Work/proj/lette_challenge/kitty-specs/001-lette-ai-inbox-triage-mvp/plan.md`
  - `/home/maksym/Work/proj/lette_challenge/kitty-specs/001-lette-ai-inbox-triage-mvp/quickstart.md`
- Constitution file is absent. Use the plan’s governance defaults: strict typing, fail-closed boundaries, integration-first quality gates.
- This is the shared base for every other work package. Avoid temporary layout choices.
- Frontend implementation is out of scope here, but the backend must expose an HTTP surface the frontend can consume later.

## Implementation Command

```bash
source /home/maksym/Work/proj/lette_challenge/.venv/bin/activate && spec-kitty implement WP01
```

## Subtasks & Detailed Guidance

### Subtask T001 – Create backend package layout
- **Purpose**: Establish the canonical source layout the rest of the foundation will build on.
- **Steps**:
  - Create `backend/app/` with subpackages from the implementation plan: `api/`, `core/`, `db/`, `domain/`, `schemas/`, `workflows/`, `ingest/`.
  - Create `backend/tests/` with `integration/` and `fixtures/`.
  - Add required `__init__.py` files and package entrypoints.
- **Files**:
  - `backend/app/...`
  - `backend/tests/...`
- **Parallel?**: No. This is the directory contract for the rest of the WP.
- **Notes**: Do not improvise an alternate structure. Match `plan.md`.

### Subtask T002 – Configure runtime dependencies and Dockerfile
- **Purpose**: Make the backend installable and container-runnable.
- **Steps**:
  - Update `pyproject.toml` dependencies to include FastAPI, SQLAlchemy, Alembic, psycopg, httpx, pytest, and related runtime/test packages.
  - Add any backend-specific entrypoint configuration required by the chosen package layout.
  - Create `backend/Dockerfile` targeting the backend service.
- **Files**:
  - `pyproject.toml`
  - `backend/Dockerfile`
- **Parallel?**: No.
- **Notes**: Keep dependency additions aligned with `desired-architecture.md`.

### Subtask T003 – Implement config, logging, and app bootstrap
- **Purpose**: Create one typed startup path rather than scattered runtime setup.
- **Steps**:
  - Implement typed settings in `backend/app/core/config.py`.
  - Add logging bootstrap in `backend/app/core/logging.py`.
  - Create `backend/app/main.py` with FastAPI app initialization and router registration points.
- **Files**:
  - `backend/app/core/config.py`
  - `backend/app/core/logging.py`
  - `backend/app/main.py`
- **Parallel?**: No.
- **Notes**: Use Pydantic settings patterns if appropriate. Keep room for LangFuse/PostgreSQL config that later WPs will consume.

### Subtask T004 – Create health and readiness routes
- **Purpose**: Provide a real service liveness/readiness contract for local development and tests.
- **Steps**:
  - Add route modules under `backend/app/api/routes/`.
  - Expose `GET /health` and `GET /ready`.
  - Ensure readiness checks reflect required service state, not only process startup.
- **Files**:
  - `backend/app/api/routes/health.py`
  - `backend/app/api/dependencies.py`
  - `backend/app/main.py`
- **Parallel?**: Yes, once app bootstrap shape is stable.
- **Notes**: Keep responses simple but typed and consistent.

### Subtask T005 – Create Docker Compose stack
- **Purpose**: Make local boot reproducible for every contributor.
- **Steps**:
  - Create `docker-compose.yml` with backend and PostgreSQL services.
  - Ensure environment variables line up with the typed config module.
  - Make the backend service start against the same package path used by local quickstart commands.
- **Files**:
  - `docker-compose.yml`
  - optional `.env.example` or similar config docs if needed
- **Parallel?**: Yes, once config names are known.
- **Notes**: Do not add extra infra services unless required by this WP.

## Test Strategy

- Add at least one smoke-level integration path or startup check proving:
  - the app imports successfully
  - `/health` responds
  - `/ready` is wired for real readiness logic
- Exact broader integration coverage lands in WP06; this WP only needs enough validation to avoid a dead skeleton.

## Risks & Mitigations

- **Risk**: Startup and container paths diverge.
  - **Mitigation**: Use the same app module path in quickstart, Dockerfile, and Compose.
- **Risk**: Config keys proliferate before patterns are set.
  - **Mitigation**: Centralize settings now in a single typed config module.

## Review Guidance

- Confirm the directory structure matches `plan.md`.
- Confirm runtime config is typed rather than freeform.
- Confirm health/readiness endpoints are real routes and not placeholder stubs disconnected from service state.
- Confirm Docker Compose is minimal and sufficient.

## Activity Log

- 2026-03-07T15:12:36Z – system – lane=planned – Prompt created.
- 2026-03-07T15:22:18Z – codex – shell_pid=32521 – lane=doing – Assigned agent via workflow command
- 2026-03-07T15:25:34Z – codex – shell_pid=32521 – lane=for_review – Ready for review: backend runtime skeleton, typed health/readiness, docker compose, and integration smoke test
- 2026-03-07T15:26:47Z – codex – shell_pid=60206 – lane=doing – Started review via workflow command
- 2026-03-07T15:28:18Z – codex – shell_pid=60206 – lane=planned – Moved to planned
- 2026-03-07T15:31:04Z – codex – shell_pid=32521 – lane=doing – Started implementation via workflow command
- 2026-03-07T15:32:08Z – codex – shell_pid=32521 – lane=for_review – Ready for review: fixed /ready fail-closed behavior for invalid DATABASE_URL and added 503 integration test
- 2026-03-07T15:33:45Z – codex – shell_pid=60206 – lane=doing – Started review via workflow command
- 2026-03-07T15:34:26Z – codex – shell_pid=60206 – lane=done – Review passed: readiness now fails closed on invalid DATABASE_URL and integration coverage includes 503 path | Done override: Review approval is being recorded pre-merge; merge ancestry gate will be satisfied when WP01 branch is merged into main.
