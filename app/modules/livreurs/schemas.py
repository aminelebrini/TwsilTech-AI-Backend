from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field

LivreurSortField = Literal["id", "nom", "prenom", "email", "vehicule", "zone_id"]
SortOrder = Literal["asc", "desc"]


class LivreurBase(BaseModel):
    nom: str = Field(..., min_length=2, max_length=100)
    prenom: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    telephone: str = Field(..., min_length=8, max_length=20)
    vehicule: str = Field(..., min_length=2, max_length=50)
    zone_id: int = Field(..., gt=0)


class LivreurCreate(LivreurBase):
    pass


class LivreurUpdate(BaseModel):
    nom: str | None = Field(default=None, min_length=2, max_length=100)
    prenom: str | None = Field(default=None, min_length=2, max_length=100)
    email: EmailStr | None = None
    telephone: str | None = Field(default=None, min_length=8, max_length=20)
    vehicule: str | None = Field(default=None, min_length=2, max_length=50)
    zone_id: int | None = Field(default=None, gt=0)


class LivreurResponse(LivreurBase):
    id: int
    user_id: int | None = None

    model_config = ConfigDict(from_attributes=True)


class LivreurPage(BaseModel):
    items: list[LivreurResponse]
    total: int
    skip: int
    limit: int
