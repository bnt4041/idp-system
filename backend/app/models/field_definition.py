import uuid
from datetime import datetime, timezone
from sqlalchemy import String, Text, Boolean, Integer, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import JSON

from app.database import Base


class FieldDefinition(Base):
    __tablename__ = "field_definitions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    document_type_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("document_types.id", ondelete="CASCADE"), nullable=False
    )
    code: Mapped[str] = mapped_column(String(100), nullable=False)
    label: Mapped[str] = mapped_column(String(200), nullable=False)
    data_type: Mapped[str] = mapped_column(String(30), nullable=False, default="string")
    required: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    regex_pattern: Mapped[str | None] = mapped_column(String(500), nullable=True)
    aliases_json: Mapped[list | None] = mapped_column(JSON, nullable=True)
    default_value: Mapped[str | None] = mapped_column(String(500), nullable=True)
    normalization_rules_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    # Relationships
    document_type: Mapped["DocumentType"] = relationship(back_populates="field_definitions")

    def __repr__(self):
        return f"<FieldDefinition {self.code} ({self.data_type})>"
