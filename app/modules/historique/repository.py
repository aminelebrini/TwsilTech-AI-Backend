from sqlalchemy.orm import Session

from app.modules.historique.models import HistoriqueLivraison


class HistoriqueRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_for_colis(self, colis_id: int):
        return (
            self.db.query(HistoriqueLivraison)
            .filter(HistoriqueLivraison.colis_id == colis_id)
            .order_by(HistoriqueLivraison.date_statut, HistoriqueLivraison.id)
            .all()
        )

    def get_all(
        self, skip: int, limit: int
    ):
        query = self.db.query(HistoriqueLivraison)
        total = query.count()
        items = (
            query.order_by(
                HistoriqueLivraison.date_statut.desc(),
                HistoriqueLivraison.id.desc(),
            )
            .offset(skip)
            .limit(limit)
            .all()
        )
        return items, total