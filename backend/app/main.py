from fastapi import FastAPI

from backend.app.api.routes.health import router as health_router
from backend.app.api.routes.ingest import router as ingest_router
from backend.app.api.routes.triage import router as triage_router
from backend.app.api.routes.queue import router as queue_router
from backend.app.api.routes.cases import router as cases_router
from backend.app.api.routes.threads import router as threads_router
from backend.app.api.routes.entities import router as entities_router
from backend.app.api.routes.documents import router as documents_router
from backend.app.api.routes.overrides import router as overrides_router

from backend.app.core.config import get_settings
from backend.app.core.logging import configure_logging

settings = get_settings()
configure_logging(settings.log_level)

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="Lette AI Foundation API"
)

# Base health/ready routes
app.include_router(health_router)

# API v1 routes
api_v1_prefix = "/api" # Routers ALREADY have /v1/... prefix
app.include_router(ingest_router, prefix=api_v1_prefix)
app.include_router(triage_router, prefix=api_v1_prefix)
app.include_router(queue_router, prefix=api_v1_prefix)
app.include_router(cases_router, prefix=api_v1_prefix)
app.include_router(threads_router, prefix=api_v1_prefix)
app.include_router(entities_router, prefix=api_v1_prefix)
app.include_router(documents_router, prefix=api_v1_prefix)
app.include_router(overrides_router, prefix=api_v1_prefix)
