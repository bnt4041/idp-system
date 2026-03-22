"""
Servicio de OCR que orquesta OCR + clasificación + extracción.
Usado por los workers de Celery.
"""

import time
import logging
from sqlalchemy.orm import Session

from app.ocr.pipeline import process_ocr
from app.classifiers.rule_classifier import classify_document
from app.extractors.registry import extract_data
from app.repositories.document_repository import DocumentRepository
from app.repositories.document_type_repository import DocumentTypeRepository
from app.repositories.field_definition_repository import FieldDefinitionRepository
from app.repositories.processing_log_repository import ProcessingLogRepository

logger = logging.getLogger(__name__)


class OCRService:
    def __init__(self, db: Session):
        self.db = db
        self.doc_repo = DocumentRepository(db)
        self.type_repo = DocumentTypeRepository(db)
        self.field_repo = FieldDefinitionRepository(db)
        self.log_repo = ProcessingLogRepository(db)

    def process_document(self, document_id: str) -> None:
        """Pipeline completo: OCR -> Clasificación -> Extracción."""
        doc = self.doc_repo.get_by_id(document_id)
        if not doc:
            logger.error(f"Documento no encontrado: {document_id}")
            return

        # Marcar como procesando
        self.doc_repo.update(doc, status="processing", error_message=None)
        logger.info(f"Procesando documento: {document_id}")

        try:
            # Paso 1: OCR
            ocr_result = self._step_ocr(doc)

            # Paso 2: Clasificación
            doc_type_code = self._step_classification(doc, ocr_result["text"])

            # Paso 3: Extracción
            self._step_extraction(doc, ocr_result["text"], doc_type_code)

            # Marcar como procesado
            self.doc_repo.update(doc, status="processed")
            logger.info(f"Documento procesado exitosamente: {document_id}")

        except Exception as e:
            error_msg = f"Error procesando documento: {str(e)}"
            logger.error(error_msg, exc_info=True)
            self.doc_repo.update(doc, status="error", error_message=error_msg)
            self.log_repo.create(
                document_id=document_id,
                step="pipeline",
                status="error",
                message=error_msg,
            )

    def _step_ocr(self, doc) -> dict:
        """Ejecuta OCR y guarda resultados."""
        start = time.time()
        self.log_repo.create(document_id=doc.id, step="ocr", status="started")

        try:
            ocr_result = process_ocr(doc.stored_path)
            duration = int((time.time() - start) * 1000)

            self.doc_repo.update(
                doc,
                ocr_text=ocr_result.text,
                ocr_raw_json={"blocks": ocr_result.blocks},
                ocr_confidence=ocr_result.confidence,
                page_count=ocr_result.page_count,
            )

            self.log_repo.create(
                document_id=doc.id,
                step="ocr",
                status="completed",
                message=f"OCR completado. {len(ocr_result.text)} caracteres extraídos.",
                details_json={
                    "confidence": ocr_result.confidence,
                    "page_count": ocr_result.page_count,
                    "text_length": len(ocr_result.text),
                },
                duration_ms=duration,
            )

            return ocr_result.to_dict()

        except Exception as e:
            duration = int((time.time() - start) * 1000)
            self.log_repo.create(
                document_id=doc.id,
                step="ocr",
                status="error",
                message=str(e),
                duration_ms=duration,
            )
            raise

    def _step_classification(self, doc, text: str) -> str:
        """Clasifica el tipo de documento."""
        start = time.time()
        self.log_repo.create(document_id=doc.id, step="classification", status="started")

        try:
            doc_type_code, confidence = classify_document(text)
            duration = int((time.time() - start) * 1000)

            # Buscar tipo en BD
            doc_type = self.type_repo.get_by_code(doc_type_code)
            update_kwargs = {"detected_type": doc_type_code}
            if doc_type:
                update_kwargs["document_type_id"] = doc_type.id

            self.doc_repo.update(doc, **update_kwargs)

            self.log_repo.create(
                document_id=doc.id,
                step="classification",
                status="completed",
                message=f"Clasificado como: {doc_type_code}",
                details_json={
                    "detected_type": doc_type_code,
                    "confidence": confidence,
                    "type_found_in_db": doc_type is not None,
                },
                duration_ms=duration,
            )

            return doc_type_code

        except Exception as e:
            duration = int((time.time() - start) * 1000)
            self.log_repo.create(
                document_id=doc.id,
                step="classification",
                status="error",
                message=str(e),
                duration_ms=duration,
            )
            raise

    def _step_extraction(self, doc, text: str, doc_type_code: str) -> dict:
        """Extrae datos estructurados según el tipo documental."""
        start = time.time()
        self.log_repo.create(document_id=doc.id, step="extraction", status="started")

        try:
            # Cargar field_definitions si existen
            field_defs = None
            if doc.document_type_id:
                field_defs = self.field_repo.list_by_document_type(doc.document_type_id)

            extracted = extract_data(doc_type_code, text, field_defs)
            duration = int((time.time() - start) * 1000)

            self.doc_repo.update(doc, extracted_data_json=extracted)

            self.log_repo.create(
                document_id=doc.id,
                step="extraction",
                status="completed",
                message=f"Extraídos {len(extracted)} campos",
                details_json={"fields_extracted": list(extracted.keys())},
                duration_ms=duration,
            )

            return extracted

        except Exception as e:
            duration = int((time.time() - start) * 1000)
            self.log_repo.create(
                document_id=doc.id,
                step="extraction",
                status="error",
                message=str(e),
                duration_ms=duration,
            )
            raise
