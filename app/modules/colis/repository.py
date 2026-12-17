from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.modules.clients.models import Client
from app.modules.colis.models import Colis
from app.modules.destinataires.models import Destinataire
from app.modules.historique.models import HistoriqueLivraison
from app.modules.livreurs.models import Livreur
from app.modules.zones.models import Zone


class ColisRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, colis: Colis):
        colis.historiques.append(
            HistoriqueLivraison(statut="CREATION", commentaire="Demande creee")
        )
        self.db.add(colis)
        self.db.commit()
        self.db.refresh(colis)
        return colis

    def get(self, colis_id: int):
        return self.db.query(Colis).filter(Colis.id == colis_id).first()

    def get_by_tracking_number(self, numero_suivi: str):
        return (
            self.db.query(Colis)
            .filter(Colis.numero_suivi == numero_suivi)
            .first()
        )

    def tracking_number_exists(self, numero_suivi: str):
        return self.get_by_tracking_number(numero_suivi) is not None

    def get_all(
        self,
        skip: int,
        limit: int,
        statut: str | None = None,
        zone_id: int | None = None,
        ville: str | None = None,
        priorite: str | None = None,
        search: str | None = None,
        client_id: int | None = None,
        destinataire_id: int | None = None,
        livreur_id: int | None = None,
    ):
        query = self.db.query(Colis).join(Zone, Colis.zone_id == Zone.id)
        if search:
            pattern = f"%{search}%"
            query = query.outerjoin(Client, Colis.client_id == Client.id)
            query = query.outerjoin(
                Destinataire, Colis.destinataire_id == Destinataire.id
            )
            query = query.outerjoin(Livreur, Colis.livreur_id == Livreur.id).filter(
                or_(
                    Colis.description.ilike(pattern),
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
        if ville:
            query = query.filter(Zone.nom.ilike(f"%{ville}%"))
        if priorite:
            query = query.filter(Colis.priorite == priorite)
        if client_id:
            query = query.filter(Colis.client_id == client_id)
        if destinataire_id:
            query = query.filter(Colis.destinataire_id == destinataire_id)
        if livreur_id:
            query = query.filter(Colis.livreur_id == livreur_id)

        total = query.count()
        items = (
            query.order_by(Colis.date_creation.desc(), Colis.id.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )
        return items, total

    def update(self, colis: Colis, fields: dict[str, object]):
        for field, value in fields.items():
            setattr(colis, field, value)
        self.db.commit()
        self.db.refresh(colis)
        return colis

    def assign(self, colis: Colis, livreur_id: int):
        colis.livreur_id = livreur_id
        self.db.commit()
        self.db.refresh(colis)
        return colis

    def update_status(
        self, colis: Colis, statut: str, commentaire: str | None
    ):
        colis.statut = statut
        colis.historiques.append(
            HistoriqueLivraison(statut=statut, commentaire=commentaire)
        )
        self.db.commit()
        self.db.refresh(colis)
        return colis

    def delete(self, colis: Colis):
        self.db.delete(colis)
        self.db.commit()