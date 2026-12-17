from typing import Optional
from pydantic import BaseModel, Field , ConfigDict

class ZoneBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=100, example="Casablanca , Sidi Maarouf")
    code_postal: str = Field(..., min_length=4, max_length=20, example="20000")


class ZoneCreate(ZoneBase):
    pass

class ZoneUpdate(ZoneBase):
    name: str = Field(None, min_length=2, max_length=100, example="Casablanca , Sidi Maarouf")
    code_postal: str = Field(None, min_length=4, max_length=20, example="20000")


class ZoneResponse(ZoneBase):
    id: int

    model_config = ConfigDict(from_attributes=True)