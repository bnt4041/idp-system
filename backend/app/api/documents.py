import logging
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Query, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.services.document_service import DocumentService
from app.services.feedback_service import FeedbackService
from app.schemas.document import (
    DocumentUploadResponse,
    DocumentDetail,
    DocumentListItem,
    DocumentListResponse,
    DocumentCorrectionRequest,
)
from app.schemas.processing_log import ProcessingLogResponse
from app.repositories.processing_log_repository import ProcessingLogRepository
from app.workers.tasks import process_document_task, reprocess_document_task

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("", response_model=DocumentUploadResponse, status_code=status.HTTP_201_CREATED)
def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """Subir un documento para procesamiento."""
    service = DocumentService(db)
    try:
        doc = service.upload_document(file)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    # Encolar procesamiento
    process_document_task.delay(doc.id)

    return doc


@router.get("", response_model=DocumentListResponse)
def list_documents(
    status_filter: str | None = Query(None, alias="status"),
    detected_type: str | None = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """Listar documentos con filtros opcionales."""
    service = DocumentService(db)
    items, total = service.list_documents(
        status=status_filter, detected_type=detected_type, page=page, page_size=page_size
    )
    return DocumentListResponse(
        items=[DocumentListItem.model_validate(d) for d in items],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/{document_id}", response_model=DocumentDetail)
def get_document(
    document_id: str,
    db: Session = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """Obtener detalle de un documento."""
    service = DocumentService(db)
    doc = service.get_document(document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Documento no encontrado")
    return doc


@router.get("/{document_id}/file")
def download_document_file(
    document_id: str,
    db: Session = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """Descargar el fichero original."""
    service = DocumentService(db)
    doc = service.get_document(document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Documento no encontrado")
    return FileResponse(
        path=doc.stored_path,
        filename=doc.original_filename,
        media_type=doc.mime_type,
    )


@router.post("/{document_id}/reprocess", status_code=status.HTTP_202_ACCEPTED)
def reprocess_document(
    document_id: str,
    db: Session = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """Relanzar procesamiento de un documento."""
    service = DocumentService(db)
    doc = service.get_document(document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Documento no encontrado")

    reprocess_document_task.delay(document_id)
    return {"message": "Reprocesamiento encolado", "document_id": document_id}


@router.post("/{document_id}/correct")
def correct_document(
    document_id: str,
    data: DocumentCorrectionRequest,
    db: Session = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """Guardar corrección manual de un documento."""
    fb_service = FeedbackService(db)
    try:
        feedback = fb_service.save_correction(
            document_id=document_id,
            corrected_json=data.corrected_data,
            notes=data.notes,
        )
        return {"message": "Corrección guardada", "feedback_id": feedback.id}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/{document_id}/logs", response_model=list[ProcessingLogResponse])
def get_document_logs(
    document_id: str,
    db: Session = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """Obtener logs de procesamiento de un documento."""
    repo = ProcessingLogRepository(db)
    return repo.list_by_document(document_id)
