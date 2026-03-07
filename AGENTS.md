# Lette Challenge Development Guidelines

Auto-generated from all feature plans. Last updated: 2026-03-07

## Active Technologies
- Python `3.12` for backend services; TypeScript expected for the separate React frontend workstream + FastAPI, Pydantic v2, SQLAlchemy 2.x, Alembic, LangChain, LangGraph, LangFuse, psycopg, pytest, httpx (`001-lette-ai-inbox-triage-mvp`)
- PostgreSQL for durable state; filesystem only for local fixtures and optional document storage stubs in the PoC (`001-lette-ai-inbox-triage-mvp`)

- Python `3.12` for backend services; TypeScript expected for the separate React frontend workstream + FastAPI, Pydantic v2, SQLAlchemy 2.x, Alembic, LangChain, LangGraph, LangFuse, psycopg, pytest, httpx (001-lette-ai-inbox-triage-mvp)
- PostgreSQL for durable state; filesystem only for local fixtures and optional document storage stubs in the PoC (001-lette-ai-inbox-triage-mvp)
## Project Structure
```
kitty-specs/
specs/
backend/
frontend/
infra/
scripts/
```

## Commands
- `source .venv/bin/activate`
- `docker compose up -d`
- `alembic upgrade head`
- `uvicorn backend.app.main:app --reload`
- `pytest backend/tests/integration -q`

## Code Style
- Use hard Pydantic models for structured API and workflow contracts.
- Keep SQLAlchemy persistence models separate from transfer schemas.
- Prefer integration tests for cross-boundary validation.

## Recent Changes
- `001-lette-ai-inbox-triage-mvp`: Added Python `3.12` backend foundation planning with FastAPI, SQLAlchemy, Alembic, LangChain, LangGraph, LangFuse, PostgreSQL, and integration-test-first delivery.
- 001-lette-ai-inbox-triage-mvp: Added Python `3.12` for backend services; TypeScript expected for the separate React frontend workstream + FastAPI, Pydantic v2, SQLAlchemy 2.x, Alembic, LangChain, LangGraph, LangFuse, psycopg, pytest, httpx
<!-- MANUAL ADDITIONS START -->
<!-- MANUAL ADDITIONS END -->
