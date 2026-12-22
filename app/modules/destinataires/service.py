from app.core.exceptions import (
    ConflictException,
    ENTITYNotFoundException,
    ForbiddenException,
)
from app.modules.auth.models import User
from app.modules.destinataires.models import Destinataire
from app.modules.destinataires.repository import DestinataireRepository
from app.modules.destinataires.schemas import DestinataireSortField, SortOrder


class DestinataireService:
    def __init__(self, destinataire_repo: DestinataireRepository):
        self.destinataire_repo = destinataire_repo

    def create(self, destinataire: Destinataire) -> Destinataire:
        return self.destinataire_repo.create(destinataire)

    def get(
        self, destinataire_id: int, current_user: User | None = None
    ) -> Destinataire:
        destinataire = self.destinataire_repo.get(destinataire_id)
        if destinataire is None:
            raise ENTITYNotFoundException("Destinataire", destinataire_id)
        if current_user is not None and current_user.role == "destinataire":
            own_id = (
                current_user.destinataire.id
                if current_user.destinataire is not None
                else None
            )
            if (
                own_id != destinataire_id
                and destinataire.email.casefold() != current_user.email.casefold()
            ):
                raise ForbiddenException()
        return destinataire

    def get_all(
        self,
        skip: int = 0,
        limit: int = 10,
        search: str | None = None,
        sort_by: DestinataireSortField = "id",
        sort_order: SortOrder = "asc",
    ) -> tuple[list[Destinataire], int]:
        return self.destinataire_repo.get_all(
            skip=skip,
            limit=limit,
            search=search,
            sort_by=sort_by,
            sort_order=sort_order,
        )

    def update(
        self,
        destinataire_id: int,
        fields: dict[str, object],
        current_user: User | None = None,
    ) -> Destinataire:
        destinataire = self.get(destinataire_id, current_user)
        return self.destinataire_repo.update(destinataire, fields)

    def delete(self, destinataire_id: int) -> None:
        destinataire = self.get(destinataire_id)
        if destinataire.colis:
            raise ConflictException("A recipient with parcels cannot be deleted.")
        self.destinataire_repo.delete(destinataire)
