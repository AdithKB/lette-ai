from fastapi import APIRouter, status
from fastapi.responses import JSONResponse

from backend.app.api.dependencies import is_database_ready
from backend.app.core.config import get_settings
from backend.app.schemas.shared.health import HealthResponse, ReadyResponse

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
def health_check() -> HealthResponse:
    settings = get_settings()
    return HealthResponse(status="ok", service=settings.app_name)


@router.get("/ready", response_model=ReadyResponse)
def readiness_check() -> ReadyResponse | JSONResponse:
    if not is_database_ready():
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content=ReadyResponse(status="not_ready", database="unreachable").model_dump(),
        )
    return ReadyResponse(status="ready", database="ok")
