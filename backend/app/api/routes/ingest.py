from fastapi import APIRouter, Depends, BackgroundTasks, HTTPException, Response, status
from sqlalchemy.orm import Session
from pathlib import Path

from backend.app.api.dependencies import get_db
from backend.app.domain.enums import IntakeStatus
from backend.app.schemas.api.ingest import (
    DatasetImportRequest,
    DatasetImportResponse,
    InboundMessageIntakeResponse,
    InboundMessageRequest,
)
from backend.app.ingest.importer import import_dataset
from backend.app.ingest.inbound_message_intake import InboundMessageIntakeService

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


@router.post("/messages", response_model=InboundMessageIntakeResponse, status_code=status.HTTP_201_CREATED)
def intake_message_route(
    request: InboundMessageRequest,
    response: Response,
    db: Session = Depends(get_db),
):
    service = InboundMessageIntakeService(db)
    result = service.intake(request)

    if result.intake_status == IntakeStatus.REJECTED:
        response.status_code = status.HTTP_422_UNPROCESSABLE_CONTENT
    elif result.intake_status == IntakeStatus.DUPLICATE:
        response.status_code = status.HTTP_200_OK
    else:
        response.status_code = status.HTTP_201_CREATED

    return result
