from pydantic import BaseModel, ConfigDict, EmailStr, Field


class ClientBase(BaseModel):
    nom: str = Field(..., min_length=2, max_length=100)
    prenom: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    telephone: str = Field(..., min_length=8, max_length=20)
    adresse: str = Field(..., min_length=3, max_length=255)


class ClientCreate(ClientBase):
    pass


class ClientUpdate(BaseModel):
    nom: str | None = Field(default=None, min_length=2, max_length=100)
    prenom: str | None = Field(default=None, min_length=2, max_length=100)
    email: EmailStr | None = None
    telephone: str | None = Field(default=None, min_length=8, max_length=20)
    adresse: str | None = Field(default=None, min_length=3, max_length=255)


class ClientResponse(ClientBase):
    id: int

    model_config = ConfigDict(from_attributes=True)