from datetime import datetime
from pydantic import BaseModel, Field


class FieldDefinitionBase(BaseModel):
    code: str = Field(..., min_length=1, max_length=100)
    label: str = Field(..., min_length=1, max_length=200)
    data_type: str = "string"
    required: bool = False
    regex_pattern: str | None = None
    aliases_json: list | None = None
    default_value: str | None = None
    normalization_rules_json: dict | None = None
    sort_order: int = 0


class FieldDefinitionCreate(FieldDefinitionBase):
    document_type_id: str


class FieldDefinitionUpdate(BaseModel):
    label: str | None = None
    data_type: str | None = None
    required: bool | None = None
    regex_pattern: str | None = None
    aliases_json: list | None = None
    default_value: str | None = None
    normalization_rules_json: dict | None = None
    sort_order: int | None = None


class FieldDefinitionResponse(FieldDefinitionBase):
    id: str
    document_type_id: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
