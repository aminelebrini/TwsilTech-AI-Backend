from app.modules.historique.models import HistoriqueLivraison
from app.modules.historique.schemas import HistoriquePage, HistoriqueResponse


def to_historique_response(
    historique: HistoriqueLivraison,
) -> HistoriqueResponse:
    return HistoriqueResponse.model_validate(historique)


def to_historique_page(
    items: list[HistoriqueLivraison], total: int, skip: int, limit: int
) -> HistoriquePage:
    return HistoriquePage(
        items=[to_historique_response(item) for item in items],
        total=total,
        skip=skip,
        limit=limit,
    )
