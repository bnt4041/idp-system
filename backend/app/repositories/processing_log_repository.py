from sqlalchemy.orm import Session
from app.models.processing_log import ProcessingLog


class ProcessingLogRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, **kwargs) -> ProcessingLog:
        log = ProcessingLog(**kwargs)
        self.db.add(log)
        self.db.commit()
        self.db.refresh(log)
        return log

    def list_by_document(self, document_id: str) -> list[ProcessingLog]:
        return (
            self.db.query(ProcessingLog)
            .filter(ProcessingLog.document_id == document_id)
            .order_by(ProcessingLog.created_at)
            .all()
        )
