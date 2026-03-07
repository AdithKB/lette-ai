# Implementation Plan: Lette AI Application Foundation

**Branch**: `main` | **Date**: `2026-03-07` | **Spec**: [kitty-specs/001-lette-ai-inbox-triage-mvp/spec.md](/home/maksym/Work/proj/lette_challenge/kitty-specs/001-lette-ai-inbox-triage-mvp/spec.md)
**Input**: Feature specification from `/home/maksym/Work/proj/lette_challenge/kitty-specs/001-lette-ai-inbox-triage-mvp/spec.md`

## Summary

Build the first stable backend foundation for Lette AI so the team can develop the product in parallel instead of serially. The initial implementation will deliver a typed FastAPI service, PostgreSQL persistence via SQLAlchemy and Alembic, a repeatable dataset ingestion path, a LangGraph-based triage workflow instrumented with LangFuse, a Docker Compose local stack, and integration-test coverage across the main HTTP and persistence boundaries.

The plan optimizes for fast delivery without throwaway architecture. It deliberately establishes stable domain models and API contracts now so frontend, AI, and backend work can proceed independently after the foundation lands.

## Technical Context

**Language/Version**: Python `3.12` for backend services; TypeScript expected for the separate React frontend workstream  
**Primary Dependencies**: FastAPI, Pydantic v2, SQLAlchemy 2.x, Alembic, LangChain, LangGraph, LangFuse, psycopg, pytest, httpx  
**Storage**: PostgreSQL for durable state; filesystem only for local fixtures and optional document storage stubs in the PoC  
**Testing**: Pytest, primarily integration tests executed against HTTP endpoints and real persistence boundaries  
**Target Platform**: Linux/macOS developer machines running Docker Compose; backend deployed as a containerized web service  
**Project Type**: Web application with separate backend and frontend surfaces; this plan defines the backend and the HTTP contract the frontend will consume  
**Performance Goals**: Local stack ready within 5 minutes; dataset import queryable within 2 minutes; queue/detail endpoints under 2s for local PoC conditions  
**Constraints**: Hard typed Pydantic contracts at all structured boundaries; HTTP-only backend boundary; human review required for consequential actions; fail closed on invalid AI outputs; minimal rework path for parallel extension  
**Scale/Scope**: Initial scope covers the provided `proptech-test-data.json` dataset, one backend service, one PostgreSQL database, one LangGraph triage workflow, and enough API surface to unblock frontend and future feature work

## Engineering Alignment

1. This is a foundation milestone, not a narrow inbox feature.
2. The backend owns the canonical domain model.
3. The frontend should build against typed HTTP contracts, not database assumptions.
4. AI workflows must persist typed outputs and traces rather than remaining prompt-only experiments.
5. Integration tests are the primary quality gate for this milestone.

## Constitution Check

Constitution file not present at `/home/maksym/Work/proj/lette_challenge/.kittify/constitution/constitution.md`.

Result:

1. Constitution gate is skipped for this planning cycle.
2. Governance defaults applied: typed boundaries, explicit scope, integration-first testing, and fail-closed validation.
3. This should be revisited after constitution setup, but it is not a blocker for the current PoC foundation.

## Project Structure

### Documentation (this feature)

```
kitty-specs/001-lette-ai-inbox-triage-mvp/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── openapi-foundation.yaml
└── tasks/
```

### Source Code (repository root)

```
backend/
├── app/
│   ├── api/
│   │   ├── routes/
│   │   └── dependencies.py
│   ├── core/
│   │   ├── config.py
│   │   ├── logging.py
│   │   └── observability.py
│   ├── db/
│   │   ├── base.py
│   │   ├── session.py
│   │   ├── models/
│   │   ├── repositories/
│   │   └── migrations/
│   ├── domain/
│   │   ├── enums.py
│   │   ├── services/
│   │   └── value_objects.py
│   ├── schemas/
│   │   ├── api/
│   │   ├── workflow/
│   │   └── shared/
│   ├── workflows/
│   │   └── triage/
│   ├── ingest/
│   └── main.py
├── tests/
│   ├── integration/
│   └── fixtures/
└── Dockerfile

frontend/
└── README.md

infra/
└── docker/

scripts/
└── dev/

docker-compose.yml
```

**Structure Decision**: Use a web-application split with a dedicated `backend/` service and a reserved `frontend/` directory. The frontend implementation remains separate, but the directory is intentionally part of the target structure so parallel delivery can begin without revisiting layout decisions.

## Phase Plan

### Phase 0: Foundation Decisions and Research

Goals:

1. Lock core technology choices and patterns.
2. Resolve implementation-shaping questions before coding starts.
3. Produce the reference artifacts that all workstreams use.

Outputs:

1. `research.md`
2. finalized `plan.md`
3. initial `data-model.md`
4. initial API contract draft

### Phase 1: Repository and Runtime Skeleton

Goals:

1. Create the backend source layout.
2. Add runtime and dependency configuration.
3. Stand up Docker Compose with backend and PostgreSQL.

Deliverables:

1. Python package structure under `backend/`
2. `docker-compose.yml`
3. backend Dockerfile
4. environment configuration contract
5. FastAPI app bootstrap with health and readiness endpoints

### Phase 2: Persistence and Domain Layer

Goals:

1. Establish the canonical SQLAlchemy schema.
2. Separate persistence models from Pydantic transfer models.
3. Make dataset ingestion repeatable and deterministic.

Deliverables:

1. SQLAlchemy models for core entities
2. Alembic migration chain
3. repository/data-access layer
4. dataset importer for `proptech-test-data.json`
5. seed fixtures for tests

### Phase 3: AI Workflow and Observability Layer

Goals:

1. Implement the first LangGraph triage path over stored data.
2. Enforce structured workflow I/O using Pydantic.
3. Instrument runs with LangFuse.

Deliverables:

1. triage workflow graph
2. workflow input and output schemas
3. assessment persistence logic
4. LangFuse trace integration

### Phase 4: API Contract and Review Flows

Goals:

1. Expose the stable HTTP surface the frontend can use.
2. Support queue, detail, status, and override operations.
3. Make audit history queryable.

Deliverables:

1. route modules and response schemas
2. OpenAPI contract
3. override/status update endpoints
4. case/thread/entity detail endpoints

### Phase 5: Integration Test Coverage and Developer Workflow

Goals:

1. Treat the system as a real composed application.
2. Protect core contracts before parallel feature work begins.
3. Make onboarding and local validation reliable.

Deliverables:

1. pytest integration suite
2. quickstart and runbook documentation
3. CI-ready test entrypoints

## Workstream Breakdown

### Workstream A: Domain and Persistence

Scope:

1. SQLAlchemy model definitions
2. Alembic migrations
3. repositories and transaction boundaries
4. dataset ingestion

Preconditions:

1. project skeleton exists
2. environment contract is agreed

Parallelization boundary:

1. Can proceed independently once shared enums and identifiers are agreed

### Workstream B: AI Workflow

Scope:

1. LangChain model integration
2. LangGraph state graph
3. structured extraction
4. assessment and recommendation persistence
5. LangFuse instrumentation

Preconditions:

1. core Pydantic schemas exist
2. persistence models for thread, case, assessment, and recommendation exist

Parallelization boundary:

1. Can iterate without blocking frontend as long as output contracts remain stable

### Workstream C: API Surface

Scope:

1. FastAPI route implementation
2. dependency wiring
3. API request and response schemas
4. OpenAPI contract alignment

Preconditions:

1. domain services and repositories expose stable interfaces

Parallelization boundary:

1. Frontend can build against these contracts immediately after the first stable response shapes land

### Workstream D: Frontend Consumption

Scope:

1. Dashboard-facing API consumption
2. queue/detail screen integration
3. review and override interactions

Preconditions:

1. queue and detail endpoints exist
2. OpenAPI or typed response contract is stable

Parallelization boundary:

1. Does not depend on final AI sophistication, only on stable API shapes

## Technical Decisions

1. Use PostgreSQL as the only durable application store for the foundation phase.
2. Use SQLAlchemy models for persistence and Pydantic models for all API and workflow contracts.
3. Keep LangGraph orchestration behind a domain service boundary so API handlers do not know workflow internals.
4. Ingest the provided JSON dataset into canonical tables rather than reading directly from the JSON file at runtime.
5. Keep the backend boundary HTTP-only to align with the PoC scope and future frontend integration.
6. Prefer integration tests over a large unit-test surface at this stage because cross-boundary correctness matters more than micro-abstraction coverage.

## Risks and Mitigations

| Risk | Why it matters | Mitigation |
| --- | --- | --- |
| Domain model churn | Parallel work breaks if identifiers or ownership change repeatedly. | Freeze canonical entity IDs and core enums early in `data-model.md`. |
| AI output instability | Untyped or drifting outputs will poison persistence and API contracts. | Enforce Pydantic workflow output validation and fail closed on invalid generations. |
| Over-coupled API layer | Frontend work may block if routes expose raw storage details. | Return typed view models from API schemas rather than ORM-shaped payloads. |
| Slow local setup | A fragile dev environment undermines parallel delivery. | Standardize Docker Compose and quickstart commands early. |
| Trace gaps | AI debugging becomes guesswork. | Make LangFuse integration part of the initial workflow, not a later add-on. |

## Complexity Tracking

No constitution violations identified. No special complexity exceptions are required for this plan.
