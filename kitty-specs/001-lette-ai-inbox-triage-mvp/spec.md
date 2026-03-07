# Feature Specification: Lette AI Application Foundation

**Feature**: `001-lette-ai-inbox-triage-mvp`  
**Mission**: `software-dev`  
**Status**: `Draft`  
**Created**: `2026-03-07`  
**Source Data Reference**: `proptech-test-data.json` (100 email records, thread-based history, sender metadata)

## Intent Summary

Build the core application foundation for Lette AI: the data models, backend service, AI workflow integration, persistence layer, local development stack, and stable API contracts that all later functionality can build on in parallel.

This is not a narrow triage feature. It is the bare-bones but complete product skeleton that allows parallel work on UI, richer AI workflows, more business logic, and future integrations without redesigning the base system.

## Foundation Outcome

The foundation is complete when:

1. The system can ingest the provided dataset into PostgreSQL using typed domain models and migrations.
2. A FastAPI backend exposes stable HTTP endpoints for queue, case, thread, entity, document, and override workflows.
3. A LangGraph-based triage workflow can process stored messages into structured assessments, recommendations, and traces.
4. LangFuse captures end-to-end traces for AI execution and debugging.
5. Docker Compose can boot the local development stack reliably.
6. Pytest integration tests validate the main system flows through HTTP and persistence boundaries.
7. The resulting contracts are stable enough that frontend, AI, and backend contributors can work in parallel.

## Problem Statement

Lette AI needs more than isolated triage logic. The team needs a durable base application that can support inbox triage, case management, entity history, memory, policy logic, and future extensions without repeated rewrites of the core architecture.

If the foundation is weak, every later feature will block on missing models, unstable API contracts, inconsistent state handling, or unclear integration boundaries.

## Goals

1. Establish the production-shaped PoC backend and persistence foundation quickly.
2. Define core domain models explicitly and enforce strict typed contracts.
3. Provide one working ingestion-to-triage-to-review path through the whole stack.
4. Create stable seams so multiple contributors can build in parallel.
5. Keep the scope narrow enough to ship fast, but complete enough to avoid rework.

## Scope

### In Scope

1. FastAPI backend service with typed request and response models.
2. PostgreSQL persistence using SQLAlchemy and Alembic.
3. Core domain models for messages, threads, cases, entities, documents, assessments, recommendations, overrides, and audit events.
4. Dataset ingestion from `proptech-test-data.json`.
5. LangChain + LangGraph integration for the initial triage workflow.
6. LangFuse tracing for AI workflow execution.
7. Stable HTTP endpoints for frontend and internal workflow use.
8. Docker and Docker Compose local environment.
9. Pytest integration tests for end-to-end system behavior.
10. Dependency setup and project structure needed to support further development.

### Out of Scope (For This Foundation Spec)

1. Full UI implementation and final visual design.
2. Advanced workflow automation and autonomous outbound actions.
3. Production-grade RBAC, notification systems, and heavy admin tooling.
4. External PMS/CRM/email/SMS integrations.
5. Search, feedback loops, reporting dashboards, and evaluation consoles.

## Required Technology Baseline

1. Backend API: FastAPI
2. AI building blocks: LangChain
3. AI workflow orchestration: LangGraph
4. AI tracing: LangFuse
5. Persistence: PostgreSQL + SQLAlchemy
6. Migrations: Alembic
7. Typed contracts: Pydantic
8. Test framework: Pytest, primarily integration tests
9. Runtime packaging: Docker
10. Local orchestration: Docker Compose
11. Frontend contract target: React + Vite client to be implemented separately

## Architectural Rules

1. Structured data crossing boundaries must use hard Pydantic models, not freeform dictionaries.
2. Persistence models and API transfer models must be separate.
3. All core backend behavior must be accessible over HTTP.
4. AI workflow execution must be traceable in LangFuse.
5. The backend must fail closed on invalid structured outputs rather than silently degrading to untyped data.
6. Integration tests must validate behavior through HTTP and database boundaries, not only isolated pure functions.

## Parallel Delivery Boundaries

The foundation must create clear workstreams that can proceed in parallel after this spec is implemented.

### Workstream A: Persistence and Domain Layer

Owns:

1. SQLAlchemy models
2. Alembic migrations
3. repository/data-access layer
4. seed and ingestion pipeline

Stable outputs:

1. Core database schema
2. typed repository interfaces
3. seed/import commands

### Workstream B: AI Workflow Layer

Owns:

1. LangChain integrations
2. LangGraph workflow definition
3. structured extraction and assessment pipeline
4. LangFuse instrumentation

Stable outputs:

1. typed workflow input and output schemas
2. triage orchestration entrypoint
3. audit-friendly evidence references

### Workstream C: API Layer

Owns:

1. FastAPI routes
2. request and response models
3. override and status update endpoints
4. OpenAPI contract

Stable outputs:

1. HTTP contract for frontend consumption
2. health, ingestion, queue, case, thread, entity, document, and override endpoints

### Workstream D: Frontend Integration Surface

Owns:

1. API consumption contract
2. typed frontend-facing response shapes
3. dashboard-ready endpoint design

Stable outputs:

1. a backend contract that frontend work can depend on without waiting for deeper AI iteration

## User Scenarios & Testing

### Primary Scenario 1: Load the Foundation Stack

A developer starts the local stack and ingests the provided dataset.  
Expected result: all services start successfully, the database is migrated, the dataset imports cleanly, and the backend can serve queue and detail endpoints.

Acceptance checks:

1. Docker Compose boots required local services.
2. Database migrations apply successfully on a clean environment.
3. Dataset ingestion creates persisted records for messages, threads, and related entities.
4. Health and readiness endpoints report healthy status.

### Primary Scenario 2: End-to-End Triage Flow

A stored thread is processed through the AI workflow.  
Expected result: the system stores a typed assessment, urgency, summary, and recommended actions, all tied to source evidence and trace data.

Acceptance checks:

1. LangGraph receives a typed workflow input object.
2. Workflow output validates into typed Pydantic models.
3. Assessment results are persisted and retrievable through HTTP.
4. LangFuse contains a trace for the workflow run.

### Primary Scenario 3: Frontend Contract Consumption

A frontend developer builds against the backend contract.  
Expected result: queue, case, thread, entity, and override endpoints are stable enough for frontend work without database-level coupling.

Acceptance checks:

1. Queue endpoint returns typed case or thread summary records.
2. Detail endpoints expose entity context, thread messages, assessments, and recommendations.
3. Override endpoint accepts and persists typed review actions.
4. OpenAPI output matches implemented endpoint behavior.

### Primary Scenario 4: Safe Review and Audit

A manager disagrees with an AI classification and overrides it.  
Expected result: the override is stored, linked to the affected assessment, and visible in audit history.

Acceptance checks:

1. Override operations are exposed by HTTP.
2. Override records are persisted with timestamp and editor identity.
3. Assessment detail shows both AI output and human override.
4. Audit trail remains queryable.

## Functional Requirements

| ID | Requirement | Acceptance Criteria | Status |
| --- | --- | --- | --- |
| FR-001 | The project must provide a runnable backend foundation using FastAPI, PostgreSQL, SQLAlchemy, Alembic, LangChain, LangGraph, LangFuse, and Pytest. | A clean environment can install dependencies and start the backend stack without manual patching. | Proposed |
| FR-002 | The system must define explicit SQLAlchemy persistence models for the core domain. | Core schema exists for messages, threads, cases, entities, documents, assessments, recommendations, overrides, and audit events. | Proposed |
| FR-003 | The system must define explicit Pydantic request and response models for all structured API and workflow boundaries. | HTTP payloads and workflow contracts validate through typed models; freeform dict payloads are not the default path. | Proposed |
| FR-004 | The system must manage schema evolution through Alembic migrations. | A fresh database can be brought to the current schema using migrations only. | Proposed |
| FR-005 | The system must ingest `proptech-test-data.json` into the database through a repeatable import flow. | Importing the dataset creates persistent records without requiring ad hoc SQL or manual inserts. | Proposed |
| FR-006 | The backend must expose HTTP endpoints for health, readiness, ingestion, queue listing, case detail, thread detail, entity detail, document detail, and override actions. | Each endpoint is implemented, typed, and reachable through the running FastAPI service. | Proposed |
| FR-007 | The system must expose a stable queue model that frontend work can consume independently of internal storage details. | Queue responses return typed summary objects rather than raw database rows. | Proposed |
| FR-008 | The system must support typed status and override operations for review workflows. | Managers can update case status and submit structured overrides through HTTP. | Proposed |
| FR-009 | The system must run a LangGraph triage workflow over stored message or thread data. | At least one end-to-end workflow path produces typed assessments and recommendations for persisted data. | Proposed |
| FR-010 | The AI workflow must persist evidence-linked assessment outputs. | Summaries, urgency, rationale, and recommendations are stored with source references. | Proposed |
| FR-011 | The system must emit LangFuse traces for AI workflow execution. | A workflow run creates a corresponding trace visible in LangFuse. | Proposed |
| FR-012 | The system must expose audit history for AI outputs and human overrides. | Audit records can be retrieved for a case or thread and show event order. | Proposed |
| FR-013 | The project must support Docker-based local development. | Docker Compose can start the required local services for backend development and testing. | Proposed |
| FR-014 | The project must provide Pytest integration tests for the main system flows. | Tests cover service startup, migration, ingestion, queue retrieval, detail retrieval, workflow execution, and override persistence. | Proposed |
| FR-015 | The foundation must be structured so additional features can be added without replacing core contracts. | Subsequent work can add richer UI, policies, and integrations by extending existing models and endpoints rather than rewriting them. | Proposed |

## Non-Functional Requirements

| ID | Requirement | Measurable Threshold | Status |
| --- | --- | --- | --- |
| NFR-001 | Local boot time | Docker Compose stack is ready for development use within 5 minutes on a clean machine. | Proposed |
| NFR-002 | Migration reliability | A clean database can migrate to the current schema with zero manual steps. | Proposed |
| NFR-003 | Ingestion speed | The provided dataset imports and becomes queryable within 2 minutes in a normal local environment. | Proposed |
| NFR-004 | API responsiveness | 95% of queue and detail requests complete in 2 seconds or less in local development conditions. | Proposed |
| NFR-005 | Type safety | Invalid structured inputs are rejected at the API or workflow boundary rather than stored unchecked. | Proposed |
| NFR-006 | Trace completeness | 100% of AI workflow executions produce a trace identifier and associated debug context. | Proposed |

## Constraints

| ID | Constraint | Status |
| --- | --- | --- |
| C-001 | The foundation must operate on the provided dataset shape before introducing broader channel ingestion. | Accepted |
| C-002 | All structured system boundaries must use typed Pydantic models. | Accepted |
| C-003 | Persistence must use PostgreSQL, SQLAlchemy, and Alembic. | Accepted |
| C-004 | HTTP is the system boundary for backend consumption in the PoC. | Accepted |
| C-005 | Human review remains required for externally consequential decisions. | Accepted |
| C-006 | The spec should optimize for fast delivery without creating throwaway architecture. | Accepted |

## Success Criteria

1. A new developer can clone the project, start the stack, run migrations, ingest the dataset, and call the main endpoints without bespoke setup work.
2. Frontend work can begin against stable queue and detail endpoints without blocking on AI workflow internals.
3. AI workflow work can iterate on LangGraph logic without changing the persistence schema for every experiment.
4. Integration tests catch regressions in ingestion, persistence, API contracts, and override behavior.
5. The foundation remains extensible enough to add dashboard UX, richer policies, and future integrations without structural rewrites.

## Key Entities

1. **Property**
Fields: `id`, `name`, `type`, `manager_name`, `unit_count`, metadata.
2. **Unit**
Fields: `id`, `property_id`, `unit_label`, metadata.
3. **Person / Organization**
Fields: `id`, `name`, `email`, `entity_type`, `role`, `company_name`, `property_id`, confidence, metadata.
4. **Lease / Tenancy**
Fields: `id`, `property_id`, `unit_id`, tenant references, start date, end date, state, metadata.
5. **Message**
Fields: `id`, `thread_id`, `thread_position`, `timestamp`, sender reference, recipients, subject, body, attachments, source payload.
6. **Thread**
Fields: `id`, latest message reference, status, current summary, unresolved items, urgency, risk tags.
7. **Case**
Fields: `id`, linked thread references, linked entity references, case type, status, priority, owner, timestamps.
8. **Document**
Fields: `id`, linked entity reference, file metadata, extracted text reference, ingestion status.
9. **Assessment**
Fields: `id`, target thread or case reference, sender classification, structured extraction, urgency, rationale, evidence references, policy flags, created timestamp.
10. **Recommended Action**
Fields: `id`, assessment reference, action text, suggested owner, target window, status, evidence references.
11. **Override**
Fields: `id`, target assessment or action reference, editor identity, override payload, reason, timestamp.
12. **Audit Event**
Fields: `id`, aggregate reference, event type, actor, payload, created timestamp.

## Required Dependencies and Services

1. FastAPI application package
2. SQLAlchemy and PostgreSQL driver
3. Alembic migration package
4. Pydantic model layer
5. LangChain and LangGraph
6. LangFuse SDK and local or hosted trace target configuration
7. Pytest and required integration-test helpers
8. Dockerfiles and Docker Compose configuration

## Dependencies

1. Agreed environment variable contract for database, model provider, and LangFuse configuration.
2. Access to `proptech-test-data.json` as the initial seed and test dataset.
3. A single canonical domain model owned by the backend foundation rather than duplicated ad hoc in each layer.
