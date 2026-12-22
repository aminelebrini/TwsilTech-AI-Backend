from datetime import datetime
from typing import Literal

from pydantic import BaseModel, EmailStr, Field, field_validator, model_validator

UserRole = Literal["admin", "client", "livreur", "destinataire"]
SignupRole = Literal["client", "livreur", "destinataire"]


class SignupRequest(BaseModel):
    nom: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)
    role: SignupRole
    prenom: str | None = Field(default=None, min_length=2, max_length=100)
    telephone: str | None = Field(default=None, min_length=8, max_length=20)
    adresse: str | None = Field(default=None, min_length=3, max_length=255)
    vehicule: str | None = Field(default=None, min_length=2, max_length=50)
    zone_id: int | None = Field(default=None, gt=0)

    @field_validator("password")
    @classmethod
    def validate_password_bytes(cls, password: str) -> str:
        if len(password.encode("utf-8")) > 72:
            raise ValueError("Password must be at most 72 bytes for bcrypt.")
        return password

    @model_validator(mode="after")
    def validate_profile(self) -> "SignupRequest":
        required_fields = {
            "client": ("prenom", "telephone", "adresse"),
            "livreur": ("prenom", "telephone", "vehicule", "zone_id"),
            "destinataire": (),
        }[self.role]
        missing_fields = [
            field for field in required_fields if getattr(self, field) is None
        ]
        if missing_fields:
            raise ValueError(
                f"Required for role '{self.role}': {', '.join(missing_fields)}."
            )
        return self


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(max_length=72)

    @field_validator("password")
    @classmethod
    def validate_password_bytes(cls, password: str) -> str:
        if len(password.encode("utf-8")) > 72:
            raise ValueError("Password must be at most 72 bytes for bcrypt.")
        return password


class AuthUserResponse(BaseModel):
    id: int
    nom: str
    email: EmailStr
    role: UserRole
    is_active: bool
    created_at: datetime
    client_id: int | None = None
    livreur_id: int | None = None
    destinataire_id: int | None = None


class TokenResponse(BaseModel):
    access_token: str
    token_type: Literal["bearer"]
    user: AuthUserResponse
