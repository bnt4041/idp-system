from sqlalchemy.orm import Session
from app.models.document_type import DocumentType


class DocumentTypeRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, **kwargs) -> DocumentType:
        dt = DocumentType(**kwargs)
        self.db.add(dt)
        self.db.commit()
        self.db.refresh(dt)
        return dt

    def get_by_id(self, dt_id: str) -> DocumentType | None:
        return self.db.query(DocumentType).filter(DocumentType.id == dt_id).first()

    def get_by_code(self, code: str) -> DocumentType | None:
        return self.db.query(DocumentType).filter(DocumentType.code == code).first()

    def list_all(self, active_only: bool = False) -> list[DocumentType]:
        query = self.db.query(DocumentType)
        if active_only:
            query = query.filter(DocumentType.is_active == True)  # noqa: E712
        return query.order_by(DocumentType.name).all()

    def update(self, dt: DocumentType, **kwargs) -> DocumentType:
        for key, value in kwargs.items():
            if value is not None and hasattr(dt, key):
                setattr(dt, key, value)
        self.db.commit()
        self.db.refresh(dt)
        return dt

    def delete(self, dt: DocumentType) -> None:
        self.db.delete(dt)
        self.db.commit()
