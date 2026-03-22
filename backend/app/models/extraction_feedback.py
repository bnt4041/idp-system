import uuid
from datetime import datetime, timezone
from sqlalchemy import String, Text, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import JSON

from app.database import Base


class ExtractionFeedback(Base):
    __tablename__ = "extraction_feedback"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    document_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("documents.id", ondelete="CASCADE"), nullable=False
    )
    document_type_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("document_types.id"), nullable=True
    )
    original_ocr_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    original_extracted_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    corrected_json: Mapped[dict] = mapped_column(JSON, nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    # Relationships
    document: Mapped["Document"] = relationship(back_populates="feedbacks")
    document_type: Mapped["DocumentType | None"] = relationship(back_populates="feedbacks")

    def __repr__(self):
        return f"<ExtractionFeedback {self.id} for doc {self.document_id}>"
