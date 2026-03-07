from fastapi import APIRouter, Depends, BackgroundTasks, HTTPException
from sqlalchemy.orm import Session
from pathlib import Path

from backend.app.api.dependencies import get_db
from backend.app.schemas.api.ingest import DatasetImportRequest, DatasetImportResponse
from backend.app.ingest.importer import import_dataset

router = APIRouter(prefix="/v1/ingest", tags=["ingest"])

@router.post("/dataset", response_model=DatasetImportResponse, status_code=202)
def import_dataset_route(
    request: DatasetImportRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    file_path = Path(request.source_path)
    if not file_path.exists():
        raise HTTPException(status_code=404, detail=f"Dataset file not found at {request.source_path}")
    
    # Run import in background as it can be slow
    background_tasks.add_task(import_dataset, str(file_path), db)
    
    return DatasetImportResponse(
        import_id="async-import",
        status="accepted"
    )
