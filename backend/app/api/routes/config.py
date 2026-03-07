"""Configuration endpoints — autonomy threshold."""

from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter(prefix="/api/config", tags=["config"])

AUTONOMY_THRESHOLD: dict[str, float] = {"value": 0.85}


class ThresholdResponse(BaseModel):
    autonomy_threshold: float


class ThresholdUpdate(BaseModel):
    autonomy_threshold: float


@router.get("/autonomy-threshold", response_model=ThresholdResponse)
def get_autonomy_threshold() -> ThresholdResponse:
    return ThresholdResponse(autonomy_threshold=AUTONOMY_THRESHOLD["value"])


@router.put("/autonomy-threshold", response_model=ThresholdResponse)
def set_autonomy_threshold(body: ThresholdUpdate) -> ThresholdResponse:
    AUTONOMY_THRESHOLD["value"] = body.autonomy_threshold
    return ThresholdResponse(autonomy_threshold=AUTONOMY_THRESHOLD["value"])
