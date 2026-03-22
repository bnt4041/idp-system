from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import PlainTextResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.services.document_service import DocumentService
from app.services.export_service import ExportService

router = APIRouter()


@router.get("/{document_id}/json")
def export_json(
    document_id: str,
    db: Session = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    doc = DocumentService(db).get_document(document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Documento no encontrado")

    data = doc.corrected_data_json or doc.extracted_data_json
    if not data:
        raise HTTPException(status_code=404, detail="Sin datos extraídos")

    return {"document_id": doc.id, "type": doc.detected_type, "data": data}


@router.get("/{document_id}/csv")
def export_csv(
    document_id: str,
    db: Session = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    doc = DocumentService(db).get_document(document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Documento no encontrado")

    data = doc.corrected_data_json or doc.extracted_data_json
    if not data:
        raise HTTPException(status_code=404, detail="Sin datos extraídos")

    csv_content = ExportService.to_csv(data)
    return PlainTextResponse(content=csv_content, media_type="text/csv",
                             headers={"Content-Disposition": f"attachment; filename={doc.id}.csv"})


@router.get("/{document_id}/text")
def export_text(
    document_id: str,
    db: Session = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    doc = DocumentService(db).get_document(document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Documento no encontrado")

    data = doc.corrected_data_json or doc.extracted_data_json
    if not data:
        raise HTTPException(status_code=404, detail="Sin datos extraídos")

    text_content = ExportService.to_text(data, doc.detected_type)
    return PlainTextResponse(content=text_content, media_type="text/plain")
