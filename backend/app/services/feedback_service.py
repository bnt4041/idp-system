import logging
from sqlalchemy.orm import Session

from app.models.document import Document
from app.repositories.document_repository import DocumentRepository
from app.repositories.feedback_repository import FeedbackRepository

logger = logging.getLogger(__name__)


class FeedbackService:
    def __init__(self, db: Session):
        self.db = db
        self.doc_repo = DocumentRepository(db)
        self.fb_repo = FeedbackRepository(db)

    def save_correction(self, document_id: str, corrected_json: dict, notes: str | None = None):
        """Guarda corrección humana y actualiza el documento."""
        doc = self.doc_repo.get_by_id(document_id)
        if not doc:
            raise ValueError(f"Documento no encontrado: {document_id}")

        # Crear registro de feedback (dataset de entrenamiento)
        feedback = self.fb_repo.create(
            document_id=document_id,
            document_type_id=doc.document_type_id,
            original_ocr_text=doc.ocr_text,
            original_extracted_json=doc.extracted_data_json,
            corrected_json=corrected_json,
            notes=notes,
        )

        # Actualizar documento con datos corregidos
        self.doc_repo.update(doc, corrected_data_json=corrected_json, status="corrected")

        logger.info(f"Corrección guardada para documento {document_id}")
        return feedback

    def list_feedback(self, page: int = 1, page_size: int = 20):
        return self.fb_repo.list_all(page=page, page_size=page_size)

    def list_feedback_by_document(self, document_id: str):
        return self.fb_repo.list_by_document(document_id)

    def list_feedback_by_type(self, document_type_id: str, limit: int = 100):
        return self.fb_repo.list_by_type(document_type_id, limit=limit)
