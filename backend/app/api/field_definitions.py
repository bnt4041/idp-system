from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.repositories.field_definition_repository import FieldDefinitionRepository
from app.schemas.field_definition import (
    FieldDefinitionCreate,
    FieldDefinitionUpdate,
    FieldDefinitionResponse,
)

router = APIRouter()


@router.get("/by-type/{document_type_id}", response_model=list[FieldDefinitionResponse])
def list_fields_by_type(
    document_type_id: str,
    db: Session = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    repo = FieldDefinitionRepository(db)
    return repo.list_by_document_type(document_type_id)


@router.get("/{field_id}", response_model=FieldDefinitionResponse)
def get_field(
    field_id: str,
    db: Session = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    repo = FieldDefinitionRepository(db)
    fd = repo.get_by_id(field_id)
    if not fd:
        raise HTTPException(status_code=404, detail="Campo no encontrado")
    return fd


@router.post("", response_model=FieldDefinitionResponse, status_code=201)
def create_field(
    data: FieldDefinitionCreate,
    db: Session = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    repo = FieldDefinitionRepository(db)
    return repo.create(**data.model_dump())


@router.put("/{field_id}", response_model=FieldDefinitionResponse)
def update_field(
    field_id: str,
    data: FieldDefinitionUpdate,
    db: Session = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    repo = FieldDefinitionRepository(db)
    fd = repo.get_by_id(field_id)
    if not fd:
        raise HTTPException(status_code=404, detail="Campo no encontrado")
    return repo.update(fd, **data.model_dump(exclude_unset=True))


@router.delete("/{field_id}", status_code=204)
def delete_field(
    field_id: str,
    db: Session = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    repo = FieldDefinitionRepository(db)
    fd = repo.get_by_id(field_id)
    if not fd:
        raise HTTPException(status_code=404, detail="Campo no encontrado")
    repo.delete(fd)
