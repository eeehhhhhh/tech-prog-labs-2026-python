from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, field_validator
from pydantic.alias_generators import to_camel


class RequestDto(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel)


Code = Annotated[str, Field(pattern=r"\S")]


class CreateHeroRequest(RequestDto):
    name: str = Field(
        min_length=1,
        max_length=20,
        pattern=r"^[\p{L}\p{N} _-]+$"
    )
    hero_class_code: Code

    @field_validator("name")
    @classmethod
    def name_has_content(cls, value):
        if not value.strip():
            raise ValueError("Имя не может состоять из пробелов")

        return value


class PurchaseRequest(RequestDto):
    item_code: Code


class InventoryRequest(RequestDto):
    inventory_index: int = Field(ge=0)


class ExpeditionRequest(RequestDto):
    location_code: Code
    tactic_code: Code