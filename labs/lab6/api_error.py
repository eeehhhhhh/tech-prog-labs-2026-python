from typing import Literal
from pydantic import BaseModel


ErrorCode = Literal[
    "VALIDATION_ERROR",
    "UNKNOWN_CODE",
    "INVALID_INVENTORY_INDEX",
    "HERO_NOT_FOUND",
    "HERO_NAME_TAKEN",
    "INSUFFICIENT_GOLD",
    "INTERNAL_ERROR",
]


class FieldError(BaseModel):
    field: str
    message: str


class ApiError(BaseModel):
    code: ErrorCode
    message: str
    fields: list[FieldError]