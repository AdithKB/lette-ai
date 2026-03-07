# Quickstart: Lette AI Application Foundation

## Purpose

This quickstart describes the expected developer flow once the foundation implementation exists.

## Prerequisites

1. Python `3.12`
2. Docker and Docker Compose
3. Project virtual environment at `/home/maksym/Work/proj/lette_challenge/.venv`
4. Access to `proptech-test-data.json`

## Local Startup

1. Activate the virtual environment:

```bash
source /home/maksym/Work/proj/lette_challenge/.venv/bin/activate
```

2. Start local services:

```bash
docker compose up -d
```

3. Apply database migrations:

```bash
alembic upgrade head
```

4. Start the backend:

```bash
uvicorn backend.app.main:app --reload
```

## Dataset Ingestion

Run the importer against the provided dataset:

```bash
python -m backend.app.ingest.import_dataset \
  --input /home/maksym/Work/proj/lette_challenge/proptech-test-data.json
```

## Basic Verification

1. Check health:

```bash
curl http://localhost:8000/health
```

2. Check readiness:

```bash
curl http://localhost:8000/ready
```

3. List queue items:

```bash
curl http://localhost:8000/api/v1/queue
```

4. Trigger or inspect triage for a thread:

```bash
curl http://localhost:8000/api/v1/threads/{thread_id}
```

## Test Execution

Run integration tests:

```bash
pytest backend/tests/integration -q
```

## Expected Outcome

After quickstart succeeds:

1. PostgreSQL is running locally.
2. The backend is serving typed HTTP endpoints.
3. Dataset records are imported into canonical tables.
4. The queue and detail routes return foundation-level data.
5. Integration tests validate the core composed flows.
