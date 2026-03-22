import uuid
from datetime import datetime, timezone
from sqlalchemy import String, Text, Float, DateTime, ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import JSON

from app.database import Base


class Document(Base):
    __tablename__ = "documents"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    original_filename: Mapped[str] = mapped_column(String(500), nullable=False)
    stored_path: Mapped[str] = mapped_column(String(1000), nullable=False)
    mime_type: Mapped[str] = mapped_column(String(100), nullable=False)
    file_size: Mapped[int] = mapped_column(nullable=True)

    # Estado: pending, processing, processed, error, corrected
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="pending", index=True)

    # Tipo detectado (code del document_type)
    detected_type: Mapped[str | None] = mapped_column(String(50), nullable=True, index=True)
    document_type_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("document_types.id"), nullable=True
    )

    # OCR
    ocr_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    ocr_raw_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    ocr_confidence: Mapped[float | None] = mapped_column(Float, nullable=True)

    # Extracción
    extracted_data_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    corrected_data_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    # Metadatos
    page_count: Mapped[int | None] = mapped_column(nullable=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    # Relationships
    document_type: Mapped["DocumentType | None"] = relationship(back_populates="documents")
    processing_logs: Mapped[list["ProcessingLog"]] = relationship(
        back_populates="document", cascade="all, delete-orphan", order_by="ProcessingLog.created_at"
    )
    feedbacks: Mapped[list["ExtractionFeedback"]] = relationship(
        back_populates="document", cascade="all, delete-orphan"
    )

    __table_args__ = (
        Index("ix_documents_status_type", "status", "detected_type"),
    )

    def __repr__(self):
        return f"<Document {self.id} - {self.original_filename} [{self.status}]>"
