from app.core.exceptions import (
    ConflictException,
    ENTITYNotFoundException,
    ForbiddenException,
)
from app.modules.auth.models import User
from app.modules.livreurs.models import Livreur
from app.modules.livreurs.repository import LivreurRepository
from app.modules.livreurs.schemas import LivreurSortField, SortOrder
from app.modules.zones.repository import ZoneRepository


class LivreurService:
    def __init__(
        self,
        livreur_repository: LivreurRepository,
        zone_repository: ZoneRepository | None = None,
    ):
        self.livreur_repository = livreur_repository
        self.zone_repository = zone_repository

    def create_livreur(self, livreur: Livreur) -> Livreur:
        if (
            self.zone_repository is not None
            and self.zone_repository.get(livreur.zone_id) is None
        ):
            raise ENTITYNotFoundException("Zone", livreur.zone_id)
        return self.livreur_repository.create(livreur)

    def get_all_livreurs(
        self,
        skip: int = 0,
        limit: int = 10,
        search: str | None = None,
        zone_id: int | None = None,
        zone: str | None = None,
        sort_by: LivreurSortField = "id",
        sort_order: SortOrder = "asc",
    ) -> tuple[list[Livreur], int]:
        return self.livreur_repository.get_all(
            skip=skip,
            limit=limit,
            search=search,
            zone_id=zone_id,
            zone=zone,
            sort_by=sort_by,
            sort_order=sort_order,
        )

    def get_livreur_by_id(
        self, livreur_id: int, current_user: User | None = None
    ) -> Livreur:
        livreur = self.livreur_repository.get(livreur_id)
        if livreur is None:
            raise ENTITYNotFoundException("Livreur", livreur_id)
        if (
            current_user is not None
            and current_user.role == "livreur"
            and (
                current_user.livreur is None
                or current_user.livreur.id != livreur_id
            )
        ):
            raise ForbiddenException()
        return livreur

    def update_livreur(
        self,
        livreur_id: int,
        fields: dict[str, object],
        current_user: User | None = None,
    ) -> Livreur:
        livreur = self.get_livreur_by_id(livreur_id, current_user)
        zone_id = fields.get("zone_id")
        if (
            isinstance(zone_id, int)
            and self.zone_repository is not None
            and self.zone_repository.get(zone_id) is None
        ):
            raise ENTITYNotFoundException("Zone", zone_id)
        return self.livreur_repository.update(livreur, fields)

    def delete_livreur(self, livreur_id: int) -> None:
        livreur = self.get_livreur_by_id(livreur_id)
        if livreur.colis:
            raise ConflictException("A courier with assigned parcels cannot be deleted.")
        self.livreur_repository.delete(livreur)
