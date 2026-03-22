from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.services.document_type_service import DocumentTypeService
from app.schemas.document_type import (
    DocumentTypeCreate,
    DocumentTypeUpdate,
    DocumentTypeResponse,
    DocumentTypeListResponse,
)

router = APIRouter()


@router.get("", response_model=DocumentTypeListResponse)
def list_document_types(
    active_only: bool = Query(False),
    db: Session = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    service = DocumentTypeService(db)
    items = service.list_types(active_only=active_only)
    return DocumentTypeListResponse(
        items=[DocumentTypeResponse.model_validate(dt) for dt in items],
        total=len(items),
    )


@router.get("/{dt_id}", response_model=DocumentTypeResponse)
def get_document_type(
    dt_id: str,
    db: Session = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    service = DocumentTypeService(db)
    dt = service.get_type(dt_id)
    if not dt:
        raise HTTPException(status_code=404, detail="Tipo documental no encontrado")
    return dt


@router.post("", response_model=DocumentTypeResponse, status_code=201)
def create_document_type(
    data: DocumentTypeCreate,
    db: Session = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    service = DocumentTypeService(db)
    try:
        return service.create_type(**data.model_dump())
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/{dt_id}", response_model=DocumentTypeResponse)
def update_document_type(
    dt_id: str,
    data: DocumentTypeUpdate,
    db: Session = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    service = DocumentTypeService(db)
    try:
        return service.update_type(dt_id, **data.model_dump(exclude_unset=True))
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.delete("/{dt_id}", status_code=204)
def delete_document_type(
    dt_id: str,
    db: Session = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    service = DocumentTypeService(db)
    try:
        service.delete_type(dt_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
