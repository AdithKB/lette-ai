# Lette AI: Desired Architecture

## Purpose
This document defines the intended technical stack for the Lette AI PoC.

The goal is not to fully design the system here, but to make the core implementation choices explicit so backend, AI, and frontend work can proceed against a shared baseline.

## Core Stack
1. Backend API: FastAPI
2. AI orchestration: LangChain
3. AI observability and tracing: LangFuse
4. Frontend application: React
5. Frontend build tool: Vite
6. Primary database: PostgreSQL
7. Test framework: Pytest
8. Containerization: Docker
9. Local multi-service orchestration: Docker Compose

## Notes on Intended Use
1. FastAPI should expose the HTTP API used by the frontend and any internal agent-facing endpoints.
2. LangChain should be used for agent orchestration, tool calling, and structured AI workflows.
3. LangFuse should capture traces, prompts, model calls, and debugging information during development.
4. React + Vite should power the frontend application; detailed frontend architecture and design decisions will be defined by the frontend owner.
5. PostgreSQL should store durable application state such as entities, threads, cases, memory, and configuration.
6. Pytest should be used primarily for integration tests, with unit tests used selectively where they add real value.
7. Docker and Docker Compose should be the default local development and execution environment.

## Explicit Scope
1. The frontend visual system, component architecture, and design language are intentionally left open for definition by another team member.
2. This document specifies the stack only; deeper service boundaries, schema design, and deployment architecture should be defined separately.
