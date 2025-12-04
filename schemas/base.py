from typing import Any

from pydantic import BaseModel, Field


class TestSchema(BaseModel):
    method: Any = Field(example="GET")
    path_params: Any
    query_params: Any
    route: Any = Field(example="/api/v1/")


class MessageSchema(BaseModel):
    message: str = Field(example="New message")


class MessageResponse(BaseModel):
    """Schema for message response"""

    message: str

    model_config = {"json_schema_extra": {"examples": [{"message": "Some response"}]}}

class TokenData(BaseModel):
    phone_number: str | None = None

    model_config = {"json_schema_extra": {"examples": [{"phone_number": "+998901234567"}]}}