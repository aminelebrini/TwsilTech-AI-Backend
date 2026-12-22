from app.modules.auth.models import User
from app.modules.auth.schemas import AuthUserResponse, SignupRequest, TokenResponse
from app.modules.clients.models import Client
from app.modules.destinataires.models import Destinataire
from app.modules.livreurs.models import Livreur


def to_user_entity(signup: SignupRequest, email: str, password_hash: str) -> User:
    return User(
        nom=signup.nom,
        email=email,
        password_hash=password_hash,
        role=signup.role,
    )


def to_client_entity_from_signup(signup: SignupRequest, email: str) -> Client:
    return Client(
        nom=signup.nom,
        prenom=signup.prenom,
        email=email,
        telephone=signup.telephone,
        adresse=signup.adresse,
    )


def to_livreur_entity_from_signup(signup: SignupRequest, email: str) -> Livreur:
    return Livreur(
        nom=signup.nom,
        prenom=signup.prenom,
        email=email,
        telephone=signup.telephone,
        vehicule=signup.vehicule,
        zone_id=signup.zone_id,
    )


def to_destinataire_entity_from_signup(
    signup: SignupRequest, email: str
) -> Destinataire:
    return Destinataire(
        nom=signup.nom,
        prenom=signup.prenom,
        email=email,
        telephone=signup.telephone,
        adresse=signup.adresse,
    )


def to_auth_user_response(user: User) -> AuthUserResponse:
    return AuthUserResponse(
        id=user.id,
        nom=user.nom,
        email=user.email,
        role=user.role,
        is_active=user.is_active,
        created_at=user.created_at,
        client_id=user.client.id if user.client is not None else None,
        livreur_id=user.livreur.id if user.livreur is not None else None,
        destinataire_id=(
            user.destinataire.id if user.destinataire is not None else None
        ),
    )


def to_token_response(access_token: str, user: User) -> TokenResponse:
    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        user=to_auth_user_response(user),
    )
