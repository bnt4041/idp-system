import logging
from app.workers.celery_app import celery_app
from app.database import SessionLocal
from app.services.ocr_service import OCRService

logger = logging.getLogger(__name__)


@celery_app.task(name="process_document", bind=True, max_retries=2)
def process_document_task(self, document_id: str):
    """
    Task de Celery para procesar un documento.
    Ejecuta el pipeline completo: OCR -> Clasificación -> Extracción
    """
    logger.info(f"[Worker] Iniciando procesamiento de documento: {document_id}")

    db = SessionLocal()
    try:
        service = OCRService(db)
        service.process_document(document_id)
        logger.info(f"[Worker] Documento procesado: {document_id}")
    except Exception as e:
        logger.error(f"[Worker] Error procesando {document_id}: {e}", exc_info=True)
        # Reintentar con backoff exponencial
        raise self.retry(exc=e, countdown=30 * (self.request.retries + 1))
    finally:
        db.close()


@celery_app.task(name="reprocess_document")
def reprocess_document_task(document_id: str):
    """Relanzar procesamiento de un documento."""
    logger.info(f"[Worker] Reprocesando documento: {document_id}")

    db = SessionLocal()
    try:
        from app.repositories.document_repository import DocumentRepository
        repo = DocumentRepository(db)
        doc = repo.get_by_id(document_id)
        if doc:
            repo.update(doc, status="pending", error_message=None,
                       ocr_text=None, ocr_raw_json=None, extracted_data_json=None,
                       detected_type=None, document_type_id=None)

        service = OCRService(db)
        service.process_document(document_id)
    except Exception as e:
        logger.error(f"[Worker] Error reprocesando {document_id}: {e}", exc_info=True)
    finally:
        db.close()
