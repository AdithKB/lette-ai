# Research: Lette AI Application Foundation

## Decision 1: Backend foundation uses FastAPI + Pydantic v2

**Decision**: Use FastAPI for the HTTP service and Pydantic v2 for all request, response, and workflow transfer models.

**Rationale**:

1. FastAPI gives an explicit HTTP boundary with automatic schema generation.
2. Pydantic fits the strict typing rule already established for the project.
3. The pair is well suited for a typed backend that frontend and AI workflows can both consume safely.

**Alternatives considered**:

1. Flask: lighter, but weaker built-in typed contract support.
2. Django: heavier than needed for the current PoC foundation.

## Decision 2: Persistence uses PostgreSQL + SQLAlchemy + Alembic

**Decision**: Use PostgreSQL as the system of record, SQLAlchemy for persistence models and data access, and Alembic for migrations.

**Rationale**:

1. The domain already requires linked entities, thread history, cases, overrides, and audit records.
2. SQLAlchemy separates persistence concerns cleanly from API contracts.
3. Alembic provides a migration history that supports parallel development safely.

**Alternatives considered**:

1. SQLite: faster to bootstrap, but too weak for the target persistence shape and less representative of intended deployment.
2. Raw SQL: possible, but increases schema and repository maintenance cost with little benefit at this stage.

## Decision 3: AI workflow uses LangChain + LangGraph + LangFuse

**Decision**: Use LangChain for model integrations and tool abstractions, LangGraph for stateful workflow orchestration, and LangFuse for trace capture.

**Rationale**:

1. The product needs stateful triage, structured extraction, recommendations, and review-friendly reasoning.
2. LangGraph is a better fit than prompt-chaining for durable workflow state and future branching.
3. LangFuse is required to debug and improve the workflow during the PoC.

**Alternatives considered**:

1. Plain SDK calls without orchestration: fast initially, but weak for future workflow branching and hard to debug systematically.
2. Homegrown tracing only: lower dependency count, but weaker observability and poorer inspection ergonomics.

## Decision 4: Integration tests are the primary quality gate

**Decision**: Focus automated coverage on integration tests that exercise HTTP endpoints, database persistence, ingestion, and workflow execution.

**Rationale**:

1. The highest risk is cross-boundary breakage, not isolated function correctness.
2. The foundation exists to unblock parallel work, so contract stability matters most.
3. Integration tests catch migration, serialization, persistence, and routing regressions together.

**Alternatives considered**:

1. Unit-test-heavy approach: useful later, but insufficient as the main gate for this milestone.
2. Manual-only testing: too fragile for a shared foundation.

## Decision 5: Canonical data is imported from the dataset into real tables

**Decision**: Import `proptech-test-data.json` into canonical database tables instead of using the JSON file as a direct runtime store.

**Rationale**:

1. The foundation must support real repository access patterns and queryable linked entities.
2. Future features depend on normalized persistence, not ad hoc file reads.
3. Integration tests become simpler and more realistic with imported fixtures.

**Alternatives considered**:

1. Read JSON directly in the backend: simpler short term, but it creates a throwaway path.
2. Hybrid direct-read and persistence approach: adds confusion with little value.

## Decision 6: Reserve frontend structure but keep frontend implementation out of this milestone

**Decision**: Define a `frontend/` target structure and stable backend contracts now, but do not implement the real frontend in this foundation milestone.

**Rationale**:

1. The backend contract must be shaped to support the upcoming frontend workstream.
2. The current milestone should not absorb UI delivery scope.
3. This keeps parallelization real without conflating backend foundation with interface execution.

**Alternatives considered**:

1. Ignore frontend structure entirely: would defer important contract decisions and create rework.
2. Build the whole frontend now: too broad for the stated foundation milestone.
