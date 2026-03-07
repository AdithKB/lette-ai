# Work Packages: Lette AI Application Foundation

**Inputs**: Design documents from `/home/maksym/Work/proj/lette_challenge/kitty-specs/001-lette-ai-inbox-triage-mvp/`
**Prerequisites**: `plan.md` (required), `spec.md` (user stories), `research.md`, `data-model.md`, `contracts/`, `quickstart.md`

**Tests**: Integration tests are required for this feature because the foundation is defined by cross-boundary correctness.

**Organization**: Fine-grained subtasks (`Txxx`) roll up into work packages (`WPxx`). Each work package is independently deliverable and testable.

**Prompt Files**: Each work package references a matching prompt file in `/home/maksym/Work/proj/lette_challenge/kitty-specs/001-lette-ai-inbox-triage-mvp/tasks/`.

**Requirement Mapping (MANDATORY)**: Each work package includes explicit requirement references for `finalize-tasks`.

## Subtask Format: `[Txxx] [P?] Description`
- **[P]** indicates the subtask can proceed in parallel.
- File paths are stated relative to the project root.

## Path Conventions
- **Web app**: `backend/app/`, `backend/tests/`, `frontend/`

---

## Work Package WP01: Runtime and Service Skeleton (Priority: P0)

**Goal**: Establish the backend repository skeleton, runtime configuration, and local service boot path.
**Independent Test**: Docker Compose starts PostgreSQL and the backend; `GET /health` and `GET /ready` respond successfully.
**Prompt**: `/tasks/WP01-runtime-and-service-skeleton.md`
**Requirement Refs**: FR-001, FR-013, NFR-001, NFR-002, C-004

### Included Subtasks
- [x] T001 Create the backend package layout under `backend/app/` and `backend/tests/` matching the implementation plan.
- [x] T002 Configure dependency installation and runtime entrypoints in `pyproject.toml`, backend package init files, and a backend Dockerfile.
- [x] T003 Implement environment/config loading, logging bootstrap, and FastAPI app startup in `backend/app/core/` and `backend/app/main.py`.
- [x] T004 [P] Create health and readiness routes plus dependency wiring in `backend/app/api/`.
- [x] T005 [P] Create `docker-compose.yml` and local service configuration for backend and PostgreSQL.

### Implementation Notes
- Create the minimal but real source layout from the plan instead of a temporary skeleton.
- Keep config typed and centralized so downstream work packages do not invent local settings patterns.
- Health and readiness should be foundation-grade endpoints, not placeholder strings disconnected from service state.

### Parallel Opportunities
- T004 and T005 can proceed in parallel once the application bootstrap shape from T001-T003 is agreed.

### Dependencies
- None.

### Risks & Mitigations
- Configuration sprawl can break parallel work. Mitigate by centralizing settings in one typed config module.
- Docker drift can stall onboarding. Mitigate by using the same runtime paths in local commands and container entrypoints.

---

## Work Package WP02: Canonical Domain and Persistence Layer (Priority: P0)

**Goal**: Implement the canonical database schema, shared enums, typed schemas, and repository foundations that every other package depends on.
**Independent Test**: A fresh PostgreSQL instance migrates successfully and the backend can create/query core records through repositories without raw SQL.
**Prompt**: `/tasks/WP02-canonical-domain-and-persistence-layer.md`
**Requirement Refs**: FR-002, FR-003, FR-004, FR-015, NFR-002, NFR-005, C-002, C-003

### Included Subtasks
- [x] T006 Define shared enums, identifiers, and value objects in `backend/app/domain/`.
- [x] T007 Implement SQLAlchemy base, session management, and core ORM models in `backend/app/db/`.
- [x] T008 Create Alembic configuration and the baseline migration for the canonical schema in `backend/app/db/migrations/`.
- [x] T009 Implement repository and transaction abstractions for messages, threads, cases, entities, assessments, and overrides in `backend/app/db/repositories/`.
- [x] T010 [P] Implement hard Pydantic shared, API, and workflow schemas in `backend/app/schemas/`.

### Implementation Notes
- Keep ORM models separate from Pydantic contracts even when fields overlap.
- Freeze canonical names for core enums now because they become API and workflow contracts immediately.
- Repositories should return typed domain-friendly objects or ORM instances behind stable interfaces, not ad hoc dict payloads.

### Parallel Opportunities
- T010 can proceed in parallel once T006 stabilizes enum names and aggregate identifiers.

### Dependencies
- Depends on WP01.

### Risks & Mitigations
- Schema churn will break multiple WPs. Mitigate by aligning directly with `data-model.md` and avoiding speculative fields.
- Migration errors can block all downstream work. Mitigate by keeping the first migration explicit and narrow.

---

## Work Package WP03: Dataset Ingestion and Seed Pipeline (Priority: P1)

**Goal**: Import `proptech-test-data.json` into canonical tables through a repeatable, idempotent ingestion flow.
**Independent Test**: Running the importer against the dataset populates properties, actors, threads, messages, and related aggregates without manual data repair.
**Prompt**: `/tasks/WP03-dataset-ingestion-and-seed-pipeline.md`
**Requirement Refs**: FR-005, FR-015, NFR-003, C-001, C-006

### Included Subtasks
- [x] T011 Build the ingestion command and service entrypoint in `backend/app/ingest/`.
- [x] T012 Normalize property, unit, actor, lease, thread, and message records from `proptech-test-data.json` into canonical entities.
- [x] T013 Persist attachments, source payload retention, and document metadata during import.
- [x] T014 Implement stable external-ID mapping and idempotent re-import handling.
- [x] T015 [P] Create reusable seed helpers and imported-data fixtures for integration tests in `backend/tests/fixtures/`.

### Implementation Notes
- The importer is not a throwaway seed script; it is the first durable data-loading path.
- Preserve raw payloads for auditability while still normalizing the canonical tables.
- Idempotency matters because test and local developer flows will rerun import repeatedly.

### Parallel Opportunities
- T015 can start once the canonical entity mapping contract from T011-T014 is clear.

### Dependencies
- Depends on WP02.

### Risks & Mitigations
- Loose mapping rules can create duplicate actors or threads. Mitigate with explicit external-ID and deduplication rules.
- Import logic can leak dataset assumptions everywhere. Mitigate by isolating format-specific parsing inside `backend/app/ingest/`.

---

## Work Package WP04: Triage Workflow and Observability (Priority: P1)

**Goal**: Implement the first LangGraph triage workflow that reads stored thread data, emits typed assessments, persists results, and captures LangFuse traces.
**Independent Test**: Triggering triage for a stored thread produces persisted assessment and recommendation records plus a visible trace ID.
**Prompt**: `/tasks/WP04-triage-workflow-and-observability.md`
**Requirement Refs**: FR-009, FR-010, FR-011, FR-015, NFR-005, NFR-006, C-002, C-005

### Included Subtasks
- [x] T016 Build model provider configuration and LangChain integration adapters in `backend/app/workflows/` and `backend/app/core/`.
- [x] T017 Define typed LangGraph state, workflow input schemas, and workflow output schemas in `backend/app/schemas/workflow/`.
- [x] T018 Implement the first triage graph nodes for context loading, structured extraction, urgency assessment, and recommendation generation in `backend/app/workflows/triage/`.
- [x] T019 Persist workflow outputs, evidence references, and workflow run identifiers through domain services and repositories.
- [x] T020 [P] Instrument LangFuse traces, metadata, and failure capture for every workflow run.
- [x] T021 Add fail-closed validation and error surfacing for invalid model outputs.

### Implementation Notes
- Keep the workflow boundary typed at entry and exit.
- LangFuse instrumentation is part of the definition of done for this WP, not optional polish.
- Do not expose raw LLM payloads directly to API callers; persist normalized assessment records instead.

### Parallel Opportunities
- T020 can proceed in parallel once workflow run boundaries and IDs are defined by T016-T019.

### Dependencies
- Depends on WP02.

### Risks & Mitigations
- Invalid structured outputs can poison persistence. Mitigate with strict schema validation and explicit failure states.
- Workflow logic can entangle routing and persistence. Mitigate by keeping orchestration in workflow services and persistence in repositories.

---

## Work Package WP05: HTTP API Surface and Review Flows (Priority: P1) 🎯 MVP

**Goal**: Expose the stable HTTP contract for queue, detail, ingestion, status, triage, and override flows so frontend and operators can use the foundation.
**Independent Test**: A client can import data, list queue items, inspect case/thread/entity/detail views, trigger triage, and submit overrides entirely over HTTP.
**Prompt**: `/tasks/WP05-http-api-surface-and-review-flows.md`
**Requirement Refs**: FR-006, FR-007, FR-008, FR-012, FR-015, NFR-004, C-004, C-005

### Included Subtasks
- [x] T022 Implement health/readiness, dataset ingestion, and triage-trigger routes in `backend/app/api/routes/`.
- [x] T023 Implement queue listing and queue view-model shaping for frontend consumption.
- [x] T024 Implement case detail, thread detail, entity detail, and document detail endpoints.
- [x] T025 Implement case status updates, override creation, and audit-history retrieval endpoints.
- [x] T026 [P] Wire API dependencies, service orchestration, and consistent error handling across routes.
- [x] T027 Align emitted OpenAPI schema and response shapes with `kitty-specs/001-lette-ai-inbox-triage-mvp/contracts/openapi-foundation.yaml`.

### Implementation Notes
- Return frontend-ready summary/detail payloads rather than exposing raw ORM models.
- Override and status routes must persist audit history, not merely mutate the latest row.
- Keep route handlers thin; domain services should own orchestration.

### Parallel Opportunities
- T027 can proceed alongside route implementation once response models stabilize.

### Dependencies
- Depends on WP02, WP03, WP04.

### Risks & Mitigations
- API drift will block frontend work. Mitigate by treating the contract file as a hard reference during implementation.
- Queue performance can degrade if detail queries leak into list endpoints. Mitigate by using dedicated queue projections or efficient repository methods.

---

## Work Package WP06: Integration Validation and Developer Workflow (Priority: P1)

**Goal**: Lock the foundation with integration coverage, quickstart validation, and CI-ready execution paths.
**Independent Test**: The integration suite passes against the composed stack and a new developer can follow `quickstart.md` without undocumented steps.
**Prompt**: `/tasks/WP06-integration-validation-and-developer-workflow.md`
**Requirement Refs**: FR-014, FR-015, NFR-001, NFR-003, NFR-004, NFR-005, NFR-006, C-006

### Included Subtasks
- [x] T028 Build pytest fixtures for app startup, database lifecycle, seed loading, and HTTP clients in `backend/tests/`.
- [x] T029 Write integration tests for service boot, migrations, health/readiness, and dataset ingestion.
- [x] T030 Write integration tests for queue and detail endpoints using imported data.
- [x] T031 Write integration tests for workflow execution, persisted assessments, and LangFuse trace plumbing.
- [x] T032 Write integration tests for case status updates, overrides, and audit-history retrieval.
- [x] T033 Validate and update `kitty-specs/001-lette-ai-inbox-triage-mvp/quickstart.md` plus CI-ready commands for the composed stack.

### Implementation Notes
- Prefer end-to-end boundary coverage over broad unit-test fanout.
- Treat seeded integration data as a stable contract fixture, not incidental test setup.
- If LangFuse needs a test-mode shim, keep it explicit and observable.

### Parallel Opportunities
- T029-T032 can be split across engineers once the relevant endpoints and workflow paths exist.

### Dependencies
- Depends on WP01, WP02, WP03, WP04, WP05.

### Risks & Mitigations
- Flaky integration setup will undermine the whole foundation. Mitigate with deterministic fixtures and isolated database state per test session.
- Quickstart drift creates onboarding debt. Mitigate by validating docs against the same commands used in tests.

---

## Dependency & Execution Summary

- **Sequence**: WP01 → WP02 → WP03/WP04 in parallel → WP05 → WP06.
- **Parallelization**: WP03 and WP04 are the main parallel branch after WP02. Within WPs, `[P]` tasks are safe split points.
- **MVP Scope**: The full foundation MVP is WP01 through WP06, but frontend-blocking contracts become available once WP05 is complete.

---

## Requirements Coverage Summary

| Requirement ID | Covered By Work Package(s) |
|----------------|----------------------------|
| FR-001 | WP01 |
| FR-002 | WP02 |
| FR-003 | WP02, WP04 |
| FR-004 | WP02 |
| FR-005 | WP03 |
| FR-006 | WP05 |
| FR-007 | WP05 |
| FR-008 | WP05 |
| FR-009 | WP04 |
| FR-010 | WP04 |
| FR-011 | WP04 |
| FR-012 | WP05 |
| FR-013 | WP01 |
| FR-014 | WP06 |
| FR-015 | WP02, WP03, WP04, WP05, WP06 |
| NFR-001 | WP01, WP06 |
| NFR-002 | WP01, WP02 |
| NFR-003 | WP03, WP06 |
| NFR-004 | WP05, WP06 |
| NFR-005 | WP02, WP04, WP06 |
| NFR-006 | WP04, WP06 |
| C-001 | WP03 |
| C-002 | WP02, WP04 |
| C-003 | WP02 |
| C-004 | WP01, WP05 |
| C-005 | WP04, WP05 |
| C-006 | WP03, WP06 |

---

## Subtask Index (Reference)

| Subtask ID | Summary | Work Package | Priority | Parallel? |
|------------|---------|--------------|----------|-----------|
| T001 | Create backend package layout | WP01 | P0 | No |
| T002 | Configure runtime dependencies and Dockerfile | WP01 | P0 | No |
| T003 | Implement config/logging/app bootstrap | WP01 | P0 | No |
| T004 | Create health/readiness routes | WP01 | P0 | Yes |
| T005 | Create Docker Compose stack | WP01 | P0 | Yes |
| T006 | Define enums and value objects | WP02 | P0 | No |
| T007 | Implement SQLAlchemy base/session/models | WP02 | P0 | No |
| T008 | Create Alembic baseline migration | WP02 | P0 | No |
| T009 | Implement repositories and transaction boundaries | WP02 | P0 | No |
| T010 | Implement hard Pydantic schemas | WP02 | P0 | Yes |
| T011 | Build ingestion command/service entrypoint | WP03 | P1 | No |
| T012 | Normalize dataset records into canonical entities | WP03 | P1 | No |
| T013 | Persist attachments and raw payload metadata | WP03 | P1 | No |
| T014 | Implement idempotent re-import logic | WP03 | P1 | No |
| T015 | Create ingestion fixtures and seed helpers | WP03 | P1 | Yes |
| T016 | Build model provider config and LangChain adapters | WP04 | P1 | No |
| T017 | Define LangGraph state and typed workflow schemas | WP04 | P1 | No |
| T018 | Implement triage graph nodes | WP04 | P1 | No |
| T019 | Persist workflow outputs and evidence | WP04 | P1 | No |
| T020 | Instrument LangFuse traces | WP04 | P1 | Yes |
| T021 | Add fail-closed workflow validation | WP04 | P1 | No |
| T022 | Implement health/ingest/triage trigger routes | WP05 | P1 | No |
| T023 | Implement queue listing endpoint | WP05 | P1 | No |
| T024 | Implement detail endpoints | WP05 | P1 | No |
| T025 | Implement status/override/audit endpoints | WP05 | P1 | No |
| T026 | Wire dependencies and error handling | WP05 | P1 | Yes |
| T027 | Align OpenAPI contract output | WP05 | P1 | Yes |
| T028 | Build pytest integration fixtures | WP06 | P1 | No |
| T029 | Test service boot and ingestion | WP06 | P1 | No |
| T030 | Test queue and detail endpoints | WP06 | P1 | No |
| T031 | Test workflow execution and traces | WP06 | P1 | No |
| T032 | Test status/override/audit flows | WP06 | P1 | No |
| T033 | Validate quickstart and CI-ready commands | WP06 | P1 | No |

<!-- status-model:start -->
## Canonical Status (Generated)
- WP01: done
- WP02: done
- WP03: done
- WP04: done
- WP05: for_review
- WP06: for_review
<!-- status-model:end -->
