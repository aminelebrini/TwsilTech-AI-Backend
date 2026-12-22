from app.core.exceptions import (
    ConflictException,
    ForbiddenException,
    UnauthorizedException,
    ValidationException,
)
from app.modules.auth import mapper
from app.modules.auth.models import User
from app.modules.auth.repository import AuthRepository
from app.modules.auth.schemas import SignupRequest
from app.modules.auth.security import create_access_token, hash_password, verify_password
from app.modules.clients.repository import ClientRepository
from app.modules.destinataires.repository import DestinataireRepository
from app.modules.livreurs.repository import LivreurRepository
from app.modules.zones.repository import ZoneRepository


class AuthService:
    def __init__(
        self,
        auth_repo: AuthRepository,
        client_repo: ClientRepository,
        livreur_repo: LivreurRepository,
        destinataire_repo: DestinataireRepository,
        zone_repo: ZoneRepository,
    ):
        self.auth_repo = auth_repo
        self.client_repo = client_repo
        self.livreur_repo = livreur_repo
        self.destinataire_repo = destinataire_repo
        self.zone_repo = zone_repo

    def signup(self, signup: SignupRequest) -> User:
        email = str(signup.email).casefold()
        if self.auth_repo.get_by_email(email) is not None:
            raise ConflictException("An account with this email already exists.")

        user = mapper.to_user_entity(signup, email, hash_password(signup.password))

        if signup.role == "client":
            if (
                self.client_repo.get_by_email(email) is not None
                or self.client_repo.get_by_telephone(signup.telephone or "") is not None
            ):
                raise ConflictException("Email or profile details already exist.")
            user.client = mapper.to_client_entity_from_signup(signup, email)
        elif signup.role == "livreur":
            if (
                self.livreur_repo.get_by_email(email) is not None
                or self.livreur_repo.get_by_telephone(signup.telephone or "") is not None
            ):
                raise ConflictException("Email or profile details already exist.")
            if signup.zone_id is None or self.zone_repo.get(signup.zone_id) is None:
                raise ValidationException("The selected zone does not exist.")
            user.livreur = mapper.to_livreur_entity_from_signup(signup, email)
        elif (
            signup.role == "destinataire"
            and signup.prenom is not None
            and signup.telephone is not None
            and signup.adresse is not None
        ):
            if (
                self.destinataire_repo.get_by_email(email) is not None
                or self.destinataire_repo.get_by_telephone(signup.telephone) is not None
            ):
                raise ConflictException("Email or profile details already exist.")
            user.destinataire = mapper.to_destinataire_entity_from_signup(signup, email)

        return self.auth_repo.create(user)

    def login(self, email: str, password: str) -> tuple[str, User]:
        user = self.auth_repo.get_by_email(email)
        if user is None or not verify_password(password, user.password_hash):
            raise UnauthorizedException("Incorrect email or password.")
        if not user.is_active:
            raise ForbiddenException("This account is inactive.")
        return create_access_token(user), user
