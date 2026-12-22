from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

ZoneSortField = Literal["id", "nom", "code_postal"]
SortOrder = Literal["asc", "desc"]


class ZoneBase(BaseModel):
    name: str = Field(
        ...,
        min_length=2,
        max_length=100,
        json_schema_extra={"example": "Casablanca , Sidi Maarouf"},
    )
    code_postal: str = Field(
        ...,
        min_length=4,
        max_length=20,
        json_schema_extra={"example": "20000"},
    )


class ZoneCreate(ZoneBase):
    pass


class ZoneUpdate(BaseModel):
    name: str | None = Field(
        default=None,
        min_length=2,
        max_length=100,
        json_schema_extra={"example": "Casablanca , Sidi Maarouf"},
    )
    code_postal: str | None = Field(
        default=None,
        min_length=4,
        max_length=20,
        json_schema_extra={"example": "20000"},
    )


class ZoneResponse(ZoneBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class ZonePage(BaseModel):
    items: list[ZoneResponse]
    total: int
    skip: int
    limit: int
