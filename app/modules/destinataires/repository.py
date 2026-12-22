from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from app.modules.destinataires.models import Destinataire
from app.modules.destinataires.schemas import DestinataireSortField, SortOrder

SORT_COLUMNS = {
    "id": Destinataire.id,
    "nom": Destinataire.nom,
    "prenom": Destinataire.prenom,
    "email": Destinataire.email,
}


class DestinataireRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, destinataire: Destinataire) -> Destinataire:
        self.db.add(destinataire)
        self.db.commit()
        self.db.refresh(destinataire)
        return destinataire

    def get(self, destinataire_id: int) -> Destinataire | None:
        return (
            self.db.query(Destinataire)
            .filter(Destinataire.id == destinataire_id)
            .first()
        )

    def get_by_email(self, email: str) -> Destinataire | None:
        return (
            self.db.query(Destinataire)
            .filter(func.lower(Destinataire.email) == email.casefold())
            .first()
        )

    def get_by_telephone(self, telephone: str) -> Destinataire | None:
        return (
            self.db.query(Destinataire)
            .filter(Destinataire.telephone == telephone)
            .first()
        )

    def get_all(
        self,
        skip: int = 0,
        limit: int = 10,
        search: str | None = None,
        sort_by: DestinataireSortField = "id",
        sort_order: SortOrder = "asc",
    ) -> tuple[list[Destinataire], int]:
        query = self.db.query(Destinataire)
        if search:
            pattern = f"%{search}%"
            query = query.filter(
                or_(
                    Destinataire.nom.ilike(pattern),
                    Destinataire.prenom.ilike(pattern),
                    Destinataire.email.ilike(pattern),
                    Destinataire.telephone.ilike(pattern),
                    Destinataire.adresse.ilike(pattern),
                )
            )
        total = query.count()
        sort_column = SORT_COLUMNS[sort_by]
        order_expr = sort_column.asc() if sort_order == "asc" else sort_column.desc()
        items = (
            query.order_by(order_expr, Destinataire.id.asc())
            .offset(skip)
            .limit(limit)
            .all()
        )
        return items, total

    def update(
        self, destinataire: Destinataire, fields: dict[str, object]
    ) -> Destinataire:
        for field, value in fields.items():
            setattr(destinataire, field, value)
        self.db.commit()
        self.db.refresh(destinataire)
        return destinataire

    def delete(self, destinataire: Destinataire) -> None:
        self.db.delete(destinataire)
        self.db.commit()
