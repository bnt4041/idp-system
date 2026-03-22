import logging
from sqlalchemy.orm import Session

from app.models.document_type import DocumentType
from app.repositories.document_type_repository import DocumentTypeRepository
from app.repositories.field_definition_repository import FieldDefinitionRepository

logger = logging.getLogger(__name__)


class DocumentTypeService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = DocumentTypeRepository(db)
        self.field_repo = FieldDefinitionRepository(db)

    def create_type(self, **kwargs) -> DocumentType:
        existing = self.repo.get_by_code(kwargs.get("code", ""))
        if existing:
            raise ValueError(f"Ya existe un tipo con código: {kwargs['code']}")
        return self.repo.create(**kwargs)

    def get_type(self, dt_id: str) -> DocumentType | None:
        return self.repo.get_by_id(dt_id)

    def get_type_by_code(self, code: str) -> DocumentType | None:
        return self.repo.get_by_code(code)

    def list_types(self, active_only: bool = False) -> list[DocumentType]:
        return self.repo.list_all(active_only=active_only)

    def update_type(self, dt_id: str, **kwargs) -> DocumentType:
        dt = self.repo.get_by_id(dt_id)
        if not dt:
            raise ValueError(f"Tipo documental no encontrado: {dt_id}")
        return self.repo.update(dt, **kwargs)

    def delete_type(self, dt_id: str) -> None:
        dt = self.repo.get_by_id(dt_id)
        if not dt:
            raise ValueError(f"Tipo documental no encontrado: {dt_id}")
        self.repo.delete(dt)

    def get_fields_for_type(self, document_type_id: str):
        return self.field_repo.list_by_document_type(document_type_id)
