from sqlalchemy.orm import Session
from app.models.field_definition import FieldDefinition


class FieldDefinitionRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, **kwargs) -> FieldDefinition:
        fd = FieldDefinition(**kwargs)
        self.db.add(fd)
        self.db.commit()
        self.db.refresh(fd)
        return fd

    def get_by_id(self, fd_id: str) -> FieldDefinition | None:
        return self.db.query(FieldDefinition).filter(FieldDefinition.id == fd_id).first()

    def list_by_document_type(self, document_type_id: str) -> list[FieldDefinition]:
        return (
            self.db.query(FieldDefinition)
            .filter(FieldDefinition.document_type_id == document_type_id)
            .order_by(FieldDefinition.sort_order)
            .all()
        )

    def update(self, fd: FieldDefinition, **kwargs) -> FieldDefinition:
        for key, value in kwargs.items():
            if value is not None and hasattr(fd, key):
                setattr(fd, key, value)
        self.db.commit()
        self.db.refresh(fd)
        return fd

    def delete(self, fd: FieldDefinition) -> None:
        self.db.delete(fd)
        self.db.commit()
