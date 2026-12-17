from app.core.exceptions import ENTITYNotFoundException
from app.modules.colis.repository import ColisRepository
from app.modules.historique.models import HistoriqueLivraison
from app.modules.historique.repository import HistoriqueRepository


class HistoriqueService:
    def __init__(
        self,
        historique_repo: HistoriqueRepository,
        colis_repo: ColisRepository,
    ):
        self.historique_repo = historique_repo
        self.colis_repo = colis_repo

    def get_for_colis(self, colis_id: int):
        if self.colis_repo.get(colis_id) is None:
            raise ENTITYNotFoundException(f"Colis {colis_id}")
        return self.historique_repo.get_for_colis(colis_id)

    def get_all(
        self, skip: int, limit: int
    ):
        return self.historique_repo.get_all(skip, limit)