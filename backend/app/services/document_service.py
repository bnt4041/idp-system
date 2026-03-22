import uuid
import shutil
import logging
from pathlib import Path
from fastapi import UploadFile

from sqlalchemy.orm import Session

from app.config import settings
from app.models.document import Document
from app.repositories.document_repository import DocumentRepository

logger = logging.getLogger(__name__)


class DocumentService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = DocumentRepository(db)

    def upload_document(self, file: UploadFile) -> Document:
        """Sube un documento, lo guarda en disco y crea el registro en BD."""
        # Validar extensión
        ext = self._get_extension(file.filename)
        if ext not in settings.allowed_extensions_list:
            raise ValueError(f"Extensión no permitida: {ext}. Permitidas: {settings.ALLOWED_EXTENSIONS}")

        # Generar ID y ruta
        doc_id = str(uuid.uuid4())
        storage_dir = settings.storage_dir / doc_id
        storage_dir.mkdir(parents=True, exist_ok=True)

        # Guardar fichero
        safe_filename = self._sanitize_filename(file.filename)
        file_path = storage_dir / safe_filename
        with open(file_path, "wb") as f:
            shutil.copyfileobj(file.file, f)

        file_size = file_path.stat().st_size

        # Validar tamaño
        if file_size > settings.max_upload_bytes:
            file_path.unlink()
            storage_dir.rmdir()
            raise ValueError(f"Archivo demasiado grande. Máximo: {settings.MAX_UPLOAD_SIZE_MB}MB")

        # Determinar MIME type
        mime_type = file.content_type or self._guess_mime(ext)

        doc = self.repo.create(
            id=doc_id,
            original_filename=file.filename,
            stored_path=str(file_path),
            mime_type=mime_type,
            file_size=file_size,
            status="pending",
        )

        logger.info(f"Documento subido: {doc.id} - {doc.original_filename}")
        return doc

    def get_document(self, doc_id: str) -> Document | None:
        return self.repo.get_by_id(doc_id)

    def list_documents(
        self, status: str | None = None, detected_type: str | None = None,
        page: int = 1, page_size: int = 20
    ):
        return self.repo.list_documents(status=status, detected_type=detected_type, page=page, page_size=page_size)

    def update_status(self, doc: Document, status: str, error_message: str | None = None) -> Document:
        kwargs = {"status": status}
        if error_message:
            kwargs["error_message"] = error_message
        return self.repo.update(doc, **kwargs)

    def save_correction(self, doc: Document, corrected_data: dict) -> Document:
        return self.repo.update(doc, corrected_data_json=corrected_data, status="corrected")

    def get_dashboard_stats(self) -> dict:
        by_status = self.repo.count_by_status()
        by_type = self.repo.count_by_type()
        total = sum(by_status.values())
        return {
            "total_documents": total,
            "by_status": by_status,
            "by_type": by_type,
        }

    @staticmethod
    def _get_extension(filename: str) -> str:
        return Path(filename).suffix.lstrip(".").lower() if filename else ""

    @staticmethod
    def _sanitize_filename(filename: str) -> str:
        """Limpia el nombre de fichero eliminando caracteres peligrosos."""
        safe = Path(filename).name
        # Reemplazar caracteres potencialmente peligrosos
        for char in ['..', '/', '\\', '\x00']:
            safe = safe.replace(char, '_')
        return safe

    @staticmethod
    def _guess_mime(ext: str) -> str:
        mime_map = {
            "pdf": "application/pdf",
            "jpg": "image/jpeg",
            "jpeg": "image/jpeg",
            "png": "image/png",
            "tif": "image/tiff",
            "tiff": "image/tiff",
        }
        return mime_map.get(ext, "application/octet-stream")
