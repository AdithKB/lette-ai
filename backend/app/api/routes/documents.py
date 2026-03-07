import uuid
from fastapi import APIRouter, Depends, HTTPException
from backend.app.api.dependencies import get_repository
from backend.app.db.repositories.document import DocumentRepository
from backend.app.schemas.api.documents import DocumentDetail

router = APIRouter(prefix="/v1/documents", tags=["documents"])

@router.get("/{document_id}", response_model=DocumentDetail)
def get_document_detail(
    document_id: uuid.UUID,
    doc_repo: DocumentRepository = Depends(get_repository(DocumentRepository))
):
    doc = doc_repo.get(document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
        
    return DocumentDetail(
        id=doc.id,
        file_name=doc.file_name,
        mime_type=doc.mime_type,
        ingestion_status=doc.ingestion_status,
        extracted_text=doc.extracted_text
    )
