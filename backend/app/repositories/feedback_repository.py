from sqlalchemy.orm import Session
from app.models.extraction_feedback import ExtractionFeedback


class FeedbackRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, **kwargs) -> ExtractionFeedback:
        fb = ExtractionFeedback(**kwargs)
        self.db.add(fb)
        self.db.commit()
        self.db.refresh(fb)
        return fb

    def list_by_document(self, document_id: str) -> list[ExtractionFeedback]:
        return (
            self.db.query(ExtractionFeedback)
            .filter(ExtractionFeedback.document_id == document_id)
            .order_by(ExtractionFeedback.created_at.desc())
            .all()
        )

    def list_by_type(self, document_type_id: str, limit: int = 100) -> list[ExtractionFeedback]:
        return (
            self.db.query(ExtractionFeedback)
            .filter(ExtractionFeedback.document_type_id == document_type_id)
            .order_by(ExtractionFeedback.created_at.desc())
            .limit(limit)
            .all()
        )

    def list_all(self, page: int = 1, page_size: int = 20) -> tuple[list[ExtractionFeedback], int]:
        query = self.db.query(ExtractionFeedback)
        total = query.count()
        items = (
            query.order_by(ExtractionFeedback.created_at.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
            .all()
        )
        return items, total
