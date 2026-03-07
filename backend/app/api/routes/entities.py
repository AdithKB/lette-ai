import uuid
from fastapi import APIRouter, Depends, HTTPException
from backend.app.api.dependencies import get_repository
from backend.app.db.repositories.actor import ActorRepository
from backend.app.schemas.api.entities import EntityDetail

router = APIRouter(prefix="/v1/entities", tags=["entities"])

@router.get("/{entity_id}", response_model=EntityDetail)
def get_entity_detail(
    entity_id: uuid.UUID,
    actor_repo: ActorRepository = Depends(get_repository(ActorRepository))
):
    actor = actor_repo.get(entity_id)
    if not actor:
        raise HTTPException(status_code=404, detail="Entity not found")
        
    return EntityDetail(
        id=actor.id,
        entity_type=actor.actor_type,
        display_name=actor.display_name or actor.email or "Unknown",
        history_summary=f"Role: {actor.role_title}, Org: {actor.organization_name}"
    )
