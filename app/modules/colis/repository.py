from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.modules.clients.models import Client
from app.modules.colis.models import Colis
from app.modules.colis.schemas import ColisSortField, SortOrder
from app.modules.destinataires.models import Destinataire
from app.modules.livreurs.models import Livreur
from app.modules.zones.models import Zone

SORT_COLUMNS = {
    "id": Colis.id,
    "date_creation": Colis.date_creation,
    "date_modification": Colis.date_modification,
    "statut": Colis.statut,
    "priorite": Colis.priorite,
    "poids": Colis.poids,
    "ville_destination": Colis.ville_destination,
    "numero_suivi": Colis.numero_suivi,
}


class ColisRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, colis: Colis) -> Colis:
        self.db.add(colis)
        self.db.commit()
        self.db.refresh(colis)
        return colis

    def get(self, colis_id: int) -> Colis | None:
        return self.db.query(Colis).filter(Colis.id == colis_id).first()

    def get_by_tracking_number(self, numero_suivi: str) -> Colis | None:
        return (
            self.db.query(Colis)
            .filter(Colis.numero_suivi == numero_suivi)
            .first()
        )

    def tracking_number_exists(self, numero_suivi: str) -> bool:
        return self.get_by_tracking_number(numero_suivi) is not None

    def get_all(
        self,
        skip: int,
        limit: int,
        statut: str | None = None,
        zone_id: int | None = None,
        zone: str | None = None,
        ville: str | None = None,
        priorite: str | None = None,
        search: str | None = None,
        client_id: int | None = None,
        destinataire_id: int | None = None,
        livreur_id: int | None = None,
        sort_by: ColisSortField = "date_creation",
        sort_order: SortOrder = "desc",
    ) -> tuple[list[Colis], int]:
        query = self.db.query(Colis).join(Zone, Colis.zone_id == Zone.id)
        if search:
            pattern = f"%{search}%"
            query = query.outerjoin(Client, Colis.client_id == Client.id)
            query = query.outerjoin(
                Destinataire, Colis.destinataire_id == Destinataire.id
            )
            query = query.outerjoin(Livreur, Colis.livreur_id == Livreur.id).filter(
                or_(
                    Colis.numero_suivi.ilike(pattern),
                    Colis.description.ilike(pattern),
                    Colis.ville_destination.ilike(pattern),
                    Zone.nom.ilike(pattern),
                    Client.nom.ilike(pattern),
                    Client.prenom.ilike(pattern),
                    Client.email.ilike(pattern),
                    Destinataire.nom.ilike(pattern),
                    Destinataire.prenom.ilike(pattern),
                    Destinataire.email.ilike(pattern),
                    Destinataire.telephone.ilike(pattern),
                    Livreur.nom.ilike(pattern),
                    Livreur.prenom.ilike(pattern),
                    Livreur.email.ilike(pattern),
                    Livreur.telephone.ilike(pattern),
                )
            )
        if statut:
            query = query.filter(Colis.statut == statut)
        if zone_id:
            query = query.filter(Colis.zone_id == zone_id)
        if zone:
            query = query.filter(Zone.nom.ilike(f"%{zone}%"))
        if ville:
            query = query.filter(
                or_(
                    Colis.ville_destination.ilike(f"%{ville}%"),
                    Zone.nom.ilike(f"%{ville}%"),
                )
            )
        if priorite:
            query = query.filter(Colis.priorite == priorite)
        if client_id is not None:
            query = query.filter(Colis.client_id == client_id)
        if destinataire_id is not None:
            query = query.filter(Colis.destinataire_id == destinataire_id)
        if livreur_id is not None:
            query = query.filter(Colis.livreur_id == livreur_id)

        total = query.count()
        sort_column = SORT_COLUMNS[sort_by]
        order_expr = sort_column.asc() if sort_order == "asc" else sort_column.desc()
        tie_breaker = Colis.id.asc() if sort_order == "asc" else Colis.id.desc()
        items = (
            query.order_by(order_expr, tie_breaker)
            .offset(skip)
            .limit(limit)
            .all()
        )
        return items, total

    def save(self, colis: Colis) -> Colis:
        self.db.commit()
        self.db.refresh(colis)
        return colis

    def delete(self, colis: Colis) -> None:
        self.db.delete(colis)
        self.db.commit()
