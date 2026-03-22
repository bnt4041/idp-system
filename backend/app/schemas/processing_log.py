from datetime import datetime
from pydantic import BaseModel


class ProcessingLogResponse(BaseModel):
    id: str
    document_id: str
    step: str
    status: str
    message: str | None = None
    details_json: dict | None = None
    duration_ms: int | None = None
    created_at: datetime

    model_config = {"from_attributes": True}
