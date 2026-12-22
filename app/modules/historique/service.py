from app.core.exceptions import ENTITYNotFoundException, ForbiddenException
from app.modules.auth.models import User
from app.modules.colis.models import Colis
from app.modules.colis.repository import ColisRepository
from app.modules.destinataires.repository import DestinataireRepository
from app.modules.historique.models import HistoriqueLivraison
from app.modules.historique.repository import HistoriqueRepository
from app.modules.historique.schemas import HistoriqueSortField, SortOrder


class HistoriqueService:
    def __init__(
        self,
        historique_repo: HistoriqueRepository,
        colis_repo: ColisRepository,
        destinataire_repo: DestinataireRepository | None = None,
    ):
        self.historique_repo = historique_repo
        self.colis_repo = colis_repo
        self.destinataire_repo = destinataire_repo

    def get_for_colis(
        self, colis_id: int, current_user: User | None = None
    ) -> list[HistoriqueLivraison]:
        colis = self.colis_repo.get(colis_id)
        if colis is None:
            raise ENTITYNotFoundException("Colis", colis_id)
        if current_user is not None:
            self._ensure_can_access_colis(colis, current_user)
        return self.historique_repo.get_for_colis(colis_id)

    def get_all(
        self,
        skip: int = 0,
        limit: int = 10,
        statut: str | None = None,
        colis_id: int | None = None,
        search: str | None = None,
        sort_by: HistoriqueSortField = "date_statut",
        sort_order: SortOrder = "desc",
    ) -> tuple[list[HistoriqueLivraison], int]:
        return self.historique_repo.get_all(
            skip=skip,
            limit=limit,
            statut=statut,
            colis_id=colis_id,
            search=search,
            sort_by=sort_by,
            sort_order=sort_order,
        )

    def _ensure_can_access_colis(self, colis: Colis, current_user: User) -> None:
        if current_user.role == "admin":
            return
        if current_user.role == "client":
            if current_user.client is None or colis.client_id != current_user.client.id:
                raise ForbiddenException()
            return
        if current_user.role == "livreur":
            if (
                current_user.livreur is None
                or colis.livreur_id != current_user.livreur.id
            ):
                raise ForbiddenException()
            return
        if current_user.role == "destinataire":
            dest_id = (
                current_user.destinataire.id
                if current_user.destinataire is not None
                else None
            )
            if dest_id is None and self.destinataire_repo is not None:
                matched = self.destinataire_repo.get_by_email(current_user.email)
                dest_id = matched.id if matched is not None else None
            if dest_id is None or colis.destinataire_id != dest_id:
                raise ForbiddenException()
