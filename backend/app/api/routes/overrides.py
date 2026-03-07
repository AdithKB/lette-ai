from fastapi import APIRouter, Depends
from backend.app.api.dependencies import get_repository
from backend.app.db.repositories.override import OverrideRepository
from backend.app.schemas.api.overrides import OverrideCreateRequest, OverrideRecord

router = APIRouter(prefix="/v1/overrides", tags=["overrides"])

@router.post("", response_model=OverrideRecord, status_code=201)
def create_override(
    request: OverrideCreateRequest,
    override_repo: OverrideRepository = Depends(get_repository(OverrideRepository))
):
    override = override_repo.create_override(
        target_type=request.target_type,
        target_id=request.target_id,
        editor_identity=request.editor_identity,
        reason=request.reason,
        override_payload=request.override_payload
    )
    
    return OverrideRecord(
        id=override.id,
        target_type=str(override.target_type),
        target_id=override.target_id,
        editor_identity=override.editor_identity,
        reason=override.reason or "",
        created_at=override.created_at
    )
