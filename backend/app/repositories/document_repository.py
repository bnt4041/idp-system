from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.document import Document


class DocumentRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, **kwargs) -> Document:
        doc = Document(**kwargs)
        self.db.add(doc)
        self.db.commit()
        self.db.refresh(doc)
        return doc

    def get_by_id(self, doc_id: str) -> Document | None:
        return self.db.query(Document).filter(Document.id == doc_id).first()

    def list_documents(
        self,
        status: str | None = None,
        detected_type: str | None = None,
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list[Document], int]:
        query = self.db.query(Document)
        if status:
            query = query.filter(Document.status == status)
        if detected_type:
            query = query.filter(Document.detected_type == detected_type)

        total = query.count()
        items = (
            query.order_by(Document.created_at.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
            .all()
        )
        return items, total

    def update(self, doc: Document, **kwargs) -> Document:
        for key, value in kwargs.items():
            if hasattr(doc, key):
                setattr(doc, key, value)
        self.db.commit()
        self.db.refresh(doc)
        return doc

    def count_by_status(self) -> dict[str, int]:
        results = (
            self.db.query(Document.status, func.count(Document.id))
            .group_by(Document.status)
            .all()
        )
        return {status: count for status, count in results}

    def count_by_type(self) -> dict[str, int]:
        results = (
            self.db.query(Document.detected_type, func.count(Document.id))
            .filter(Document.detected_type.isnot(None))
            .group_by(Document.detected_type)
            .all()
        )
        return {dtype: count for dtype, count in results}

    def delete(self, doc: Document) -> None:
        self.db.delete(doc)
        self.db.commit()
