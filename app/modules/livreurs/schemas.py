from typing import Optional
from pydantic import BaseModel, ConfigDict, EmailStr, Field


class LivreurBase(BaseModel):
    nom: str = Field(..., min_length=2, max_length=100, examples=["Alami"])
    prenom: str = Field(..., min_length=2, max_length=100, examples=["Youssef"])
    email: EmailStr = Field(..., examples=["youssef.alami@tawsiltech.ma"])
    telephone: str = Field(..., min_length=8, max_length=20, examples=["0661234567"])
    vehicule: str = Field(..., min_length=2, max_length=50, examples=["Moto"])
    zone_id: int = Field(..., gt=0, examples=[1])


class LivreurCreate(LivreurBase):
    pass


class LivreurUpdate(BaseModel):
    nom: str = Field(None, min_length=2, max_length=100)
    prenom: str = Field(None, min_length=2, max_length=100)
    email: EmailStr = None
    telephone: str = Field(None, min_length=8, max_length=20)
    vehicule: str = Field(None, min_length=2, max_length=50)
    zone_id: int = Field(None, gt=0)


class LivreurResponse(LivreurBase):
    id: int

    model_config = ConfigDict(from_attributes=True)