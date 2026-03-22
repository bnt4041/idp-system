"""initial schema

Revision ID: 001
Revises:
Create Date: 2024-01-01 00:00:00.000000
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # document_types
    op.create_table(
        "document_types",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("code", sa.String(50), unique=True, nullable=False, index=True),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("description", sa.Text, nullable=True),
        sa.Column("is_active", sa.Boolean, default=True, nullable=False),
        sa.Column("extraction_strategy", sa.String(50), default="rules", nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )

    # documents
    op.create_table(
        "documents",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("original_filename", sa.String(500), nullable=False),
        sa.Column("stored_path", sa.String(1000), nullable=False),
        sa.Column("mime_type", sa.String(100), nullable=False),
        sa.Column("file_size", sa.Integer, nullable=True),
        sa.Column("status", sa.String(20), nullable=False, default="pending", index=True),
        sa.Column("detected_type", sa.String(50), nullable=True, index=True),
        sa.Column("document_type_id", sa.String(36), sa.ForeignKey("document_types.id"), nullable=True),
        sa.Column("ocr_text", sa.Text, nullable=True),
        sa.Column("ocr_raw_json", postgresql.JSON, nullable=True),
        sa.Column("ocr_confidence", sa.Float, nullable=True),
        sa.Column("extracted_data_json", postgresql.JSON, nullable=True),
        sa.Column("corrected_data_json", postgresql.JSON, nullable=True),
        sa.Column("page_count", sa.Integer, nullable=True),
        sa.Column("error_message", sa.Text, nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_documents_status_type", "documents", ["status", "detected_type"])

    # field_definitions
    op.create_table(
        "field_definitions",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("document_type_id", sa.String(36), sa.ForeignKey("document_types.id", ondelete="CASCADE"), nullable=False),
        sa.Column("code", sa.String(100), nullable=False),
        sa.Column("label", sa.String(200), nullable=False),
        sa.Column("data_type", sa.String(30), nullable=False, default="string"),
        sa.Column("required", sa.Boolean, default=False, nullable=False),
        sa.Column("regex_pattern", sa.String(500), nullable=True),
        sa.Column("aliases_json", postgresql.JSON, nullable=True),
        sa.Column("default_value", sa.String(500), nullable=True),
        sa.Column("normalization_rules_json", postgresql.JSON, nullable=True),
        sa.Column("sort_order", sa.Integer, default=0, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )

    # extraction_feedback
    op.create_table(
        "extraction_feedback",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("document_id", sa.String(36), sa.ForeignKey("documents.id", ondelete="CASCADE"), nullable=False),
        sa.Column("document_type_id", sa.String(36), sa.ForeignKey("document_types.id"), nullable=True),
        sa.Column("original_ocr_text", sa.Text, nullable=True),
        sa.Column("original_extracted_json", postgresql.JSON, nullable=True),
        sa.Column("corrected_json", postgresql.JSON, nullable=False),
        sa.Column("notes", sa.Text, nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )

    # processing_logs
    op.create_table(
        "processing_logs",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("document_id", sa.String(36), sa.ForeignKey("documents.id", ondelete="CASCADE"), nullable=False),
        sa.Column("step", sa.String(50), nullable=False),
        sa.Column("status", sa.String(20), nullable=False),
        sa.Column("message", sa.Text, nullable=True),
        sa.Column("details_json", postgresql.JSON, nullable=True),
        sa.Column("duration_ms", sa.Integer, nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("processing_logs")
    op.drop_table("extraction_feedback")
    op.drop_table("field_definitions")
    op.drop_table("documents")
    op.drop_table("document_types")
