# Lette AI: Desired Architecture

## Purpose
This document defines the intended technical stack for the Lette AI PoC.

The goal is not to fully design the system here, but to make the core implementation choices explicit so backend, AI, and frontend work can proceed against a shared baseline.

## Core Stack
1. Backend API: FastAPI
2. AI building blocks and tool abstractions: LangChain
3. Agent workflow orchestration: LangGraph
4. AI observability and tracing: LangFuse
5. Frontend application: React
6. Frontend build tool: Vite
7. Primary database: PostgreSQL
8. ORM and persistence layer: SQLAlchemy
9. Database migrations: Alembic
10. Typed API and transfer schemas: Pydantic
11. Test framework: Pytest
12. Containerization: Docker
13. Local multi-service orchestration: Docker Compose

## Notes on Intended Use
1. FastAPI should expose the HTTP API used by the frontend and any internal agent-facing endpoints.
2. LangChain should be used for model integrations, tool calling, and structured AI building blocks.
3. LangGraph should be used for stateful agent workflows, branching logic, retries, and human-in-the-loop transitions.
4. LangFuse should capture traces, prompts, model calls, and debugging information during development.
5. React + Vite should power the frontend application; detailed frontend architecture and design decisions will be defined by the frontend owner.
6. PostgreSQL should store durable application state such as entities, threads, cases, memory, and configuration.
7. SQLAlchemy should be used for persistence models and database access.
8. Alembic should manage schema migrations.
9. Pydantic models should be used as hard typed contracts for HTTP payloads, internal transfer objects, and structured AI inputs or outputs. Freeform `dict` contracts should be avoided unless the shape is genuinely open-ended.
10. Pytest should be used primarily for integration tests, with unit tests used selectively where they add real value.
11. Docker and Docker Compose should be the default local development and execution environment.

## Explicit Scope
1. The frontend visual system, component architecture, and design language are intentionally left open for definition by another team member.
2. This document specifies the stack only; deeper service boundaries, schema design, and deployment architecture should be defined separately.
