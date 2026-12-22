from sqlalchemy.orm import Session

from app.modules.historique.models import HistoriqueLivraison
from app.modules.historique.schemas import HistoriqueSortField, SortOrder

SORT_COLUMNS = {
    "id": HistoriqueLivraison.id,
    "date_statut": HistoriqueLivraison.date_statut,
    "statut": HistoriqueLivraison.statut,
}


class HistoriqueRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_for_colis(self, colis_id: int) -> list[HistoriqueLivraison]:
        return (
            self.db.query(HistoriqueLivraison)
            .filter(HistoriqueLivraison.colis_id == colis_id)
            .order_by(HistoriqueLivraison.date_statut, HistoriqueLivraison.id)
            .all()
        )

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
        query = self.db.query(HistoriqueLivraison)
        if statut:
            query = query.filter(HistoriqueLivraison.statut == statut)
        if colis_id is not None:
            query = query.filter(HistoriqueLivraison.colis_id == colis_id)
        if search:
            query = query.filter(
                HistoriqueLivraison.commentaire.ilike(f"%{search}%")
            )

        total = query.count()
        sort_column = SORT_COLUMNS[sort_by]
        order_expr = sort_column.asc() if sort_order == "asc" else sort_column.desc()
        tie_breaker = (
            HistoriqueLivraison.id.asc()
            if sort_order == "asc"
            else HistoriqueLivraison.id.desc()
        )
        items = (
            query.order_by(order_expr, tie_breaker)
            .offset(skip)
            .limit(limit)
            .all()
        )
        return items, total
