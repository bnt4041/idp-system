from datetime import datetime
from pydantic import BaseModel, Field


class DocumentTypeBase(BaseModel):
    code: str = Field(..., min_length=1, max_length=50)
    name: str = Field(..., min_length=1, max_length=200)
    description: str | None = None
    is_active: bool = True
    extraction_strategy: str = "rules"


class DocumentTypeCreate(DocumentTypeBase):
    pass


class DocumentTypeUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    is_active: bool | None = None
    extraction_strategy: str | None = None


class DocumentTypeResponse(DocumentTypeBase):
    id: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class DocumentTypeListResponse(BaseModel):
    items: list[DocumentTypeResponse]
    total: int
