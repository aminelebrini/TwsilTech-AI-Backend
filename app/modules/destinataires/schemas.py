from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field

DestinataireSortField = Literal["id", "nom", "prenom", "email"]
SortOrder = Literal["asc", "desc"]


class DestinataireBase(BaseModel):
    nom: str = Field(..., min_length=2, max_length=100)
    prenom: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    telephone: str = Field(..., min_length=8, max_length=20)
    adresse: str = Field(..., min_length=3, max_length=255)


class DestinataireCreate(DestinataireBase):
    pass


class DestinataireUpdate(BaseModel):
    nom: str | None = Field(default=None, min_length=2, max_length=100)
    prenom: str | None = Field(default=None, min_length=2, max_length=100)
    email: EmailStr | None = None
    telephone: str | None = Field(default=None, min_length=8, max_length=20)
    adresse: str | None = Field(default=None, min_length=3, max_length=255)


class DestinataireResponse(DestinataireBase):
    id: int
    user_id: int | None = None

    model_config = ConfigDict(from_attributes=True)


class DestinatairePage(BaseModel):
    items: list[DestinataireResponse]
    total: int
    skip: int
    limit: int
