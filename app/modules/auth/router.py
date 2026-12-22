from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.auth import mapper
from app.modules.auth.models import User
from app.modules.auth.repository import AuthRepository
from app.modules.auth.schemas import (
    AuthUserResponse,
    LoginRequest,
    SignupRequest,
    TokenResponse,
)
from app.modules.auth.security import get_current_user
from app.modules.auth.service import AuthService
from app.modules.clients.repository import ClientRepository
from app.modules.destinataires.repository import DestinataireRepository
from app.modules.livreurs.repository import LivreurRepository
from app.modules.zones.repository import ZoneRepository

router = APIRouter(prefix="/auth", tags=["Auth"])


def get_auth_service(db: Session = Depends(get_db)) -> AuthService:
    return AuthService(
        auth_repo=AuthRepository(db),
        client_repo=ClientRepository(db),
        livreur_repo=LivreurRepository(db),
        destinataire_repo=DestinataireRepository(db),
        zone_repo=ZoneRepository(db),
    )


@router.post(
    "/signup",
    response_model=AuthUserResponse,
    status_code=status.HTTP_201_CREATED,
)
def signup(
    payload: SignupRequest,
    service: AuthService = Depends(get_auth_service),
) -> AuthUserResponse:
    user = service.signup(payload)
    return mapper.to_auth_user_response(user)


@router.post("/login", response_model=TokenResponse)
def login(
    payload: LoginRequest,
    service: AuthService = Depends(get_auth_service),
) -> TokenResponse:
    access_token, user = service.login(str(payload.email), payload.password)
    return mapper.to_token_response(access_token, user)


@router.get("/me", response_model=AuthUserResponse)
def get_me(
    current_user: User = Depends(get_current_user),
) -> AuthUserResponse:
    return mapper.to_auth_user_response(current_user)
