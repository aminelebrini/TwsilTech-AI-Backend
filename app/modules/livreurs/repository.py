from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from app.modules.livreurs.models import Livreur
from app.modules.livreurs.schemas import LivreurSortField, SortOrder
from app.modules.zones.models import Zone

SORT_COLUMNS = {
    "id": Livreur.id,
    "nom": Livreur.nom,
    "prenom": Livreur.prenom,
    "email": Livreur.email,
    "vehicule": Livreur.vehicule,
    "zone_id": Livreur.zone_id,
}


class LivreurRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, livreur: Livreur) -> Livreur:
        self.db.add(livreur)
        self.db.commit()
        self.db.refresh(livreur)
        return livreur

    def get(self, livreur_id: int) -> Livreur | None:
        return self.db.query(Livreur).filter(Livreur.id == livreur_id).first()

    def get_by_email(self, email: str) -> Livreur | None:
        return (
            self.db.query(Livreur)
            .filter(func.lower(Livreur.email) == email.casefold())
            .first()
        )

    def get_by_telephone(self, telephone: str) -> Livreur | None:
        return (
            self.db.query(Livreur)
            .filter(Livreur.telephone == telephone)
            .first()
        )

    def get_all(
        self,
        skip: int = 0,
        limit: int = 10,
        search: str | None = None,
        zone_id: int | None = None,
        zone: str | None = None,
        sort_by: LivreurSortField = "id",
        sort_order: SortOrder = "asc",
    ) -> tuple[list[Livreur], int]:
        query = self.db.query(Livreur).join(Zone, Livreur.zone_id == Zone.id)
        if search:
            pattern = f"%{search}%"
            query = query.filter(
                or_(
                    Livreur.nom.ilike(pattern),
                    Livreur.prenom.ilike(pattern),
                    Livreur.email.ilike(pattern),
                    Livreur.telephone.ilike(pattern),
                    Livreur.vehicule.ilike(pattern),
                    Zone.nom.ilike(pattern),
                )
            )
        if zone_id is not None:
            query = query.filter(Livreur.zone_id == zone_id)
        if zone:
            query = query.filter(Zone.nom.ilike(f"%{zone}%"))

        total = query.count()
        sort_column = SORT_COLUMNS[sort_by]
        order_expr = sort_column.asc() if sort_order == "asc" else sort_column.desc()
        items = (
            query.order_by(order_expr, Livreur.id.asc())
            .offset(skip)
            .limit(limit)
            .all()
        )
        return items, total

    def update(self, livreur: Livreur, fields: dict[str, object]) -> Livreur:
        for key, value in fields.items():
            setattr(livreur, key, value)
        self.db.commit()
        self.db.refresh(livreur)
        return livreur

    def delete(self, livreur: Livreur) -> None:
        self.db.delete(livreur)
        self.db.commit()
