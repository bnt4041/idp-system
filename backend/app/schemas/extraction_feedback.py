from datetime import datetime
from pydantic import BaseModel


class ExtractionFeedbackCreate(BaseModel):
    corrected_json: dict
    notes: str | None = None


class ExtractionFeedbackResponse(BaseModel):
    id: str
    document_id: str
    document_type_id: str | None = None
    original_ocr_text: str | None = None
    original_extracted_json: dict | None = None
    corrected_json: dict
    notes: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class FeedbackListResponse(BaseModel):
    items: list[ExtractionFeedbackResponse]
    total: int
