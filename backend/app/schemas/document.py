from datetime import datetime
from pydantic import BaseModel, Field


class DocumentBase(BaseModel):
    original_filename: str


class DocumentUploadResponse(BaseModel):
    id: str
    original_filename: str
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}


class DocumentListItem(BaseModel):
    id: str
    original_filename: str
    mime_type: str
    status: str
    detected_type: str | None = None
    ocr_confidence: float | None = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class DocumentDetail(BaseModel):
    id: str
    original_filename: str
    stored_path: str
    mime_type: str
    file_size: int | None = None
    status: str
    detected_type: str | None = None
    document_type_id: str | None = None
    ocr_text: str | None = None
    ocr_raw_json: dict | None = None
    ocr_confidence: float | None = None
    extracted_data_json: dict | None = None
    corrected_data_json: dict | None = None
    page_count: int | None = None
    error_message: str | None = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class DocumentListResponse(BaseModel):
    items: list[DocumentListItem]
    total: int
    page: int
    page_size: int


class DocumentCorrectionRequest(BaseModel):
    corrected_data: dict = Field(..., description="Datos corregidos manualmente")
    notes: str | None = Field(None, description="Notas sobre la corrección")
