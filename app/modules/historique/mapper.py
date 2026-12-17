from app.modules.historique.models import HistoriqueLivraison
from app.modules.historique.schemas import HistoriqueResponse


def to_historique_response(
    historique: HistoriqueLivraison,
):
    return HistoriqueResponse.model_validate(historique)