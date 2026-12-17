from uuid import uuid4

from fastapi import status

from app.core.exceptions import ENTITYNotFoundException, SDMSTAWSILTechException
from app.modules.clients.repository import ClientRepository
from app.modules.colis.models import Colis
from app.modules.colis.repository import ColisRepository
from app.modules.colis.schemas import ColisPriorite, ColisStatut
from app.modules.destinataires.repository import DestinataireRepository
from app.modules.livreurs.repository import LivreurRepository
from app.modules.zones.repository import ZoneRepository


class ColisService:
    def __init__(
        self,
        colis_repo: ColisRepository,
        client_repo: ClientRepository,
        destinataire_repo: DestinataireRepository,
        zone_repo: ZoneRepository,
        livreur_repo: LivreurRepository,
    ):
        self.colis_repo = colis_repo
        self.client_repo = client_repo
        self.destinataire_repo = destinataire_repo
        self.zone_repo = zone_repo
        self.livreur_repo = livreur_repo

    def create(self, colis: Colis):
        if self.client_repo.get(colis.client_id) is None:
            raise ENTITYNotFoundException(f"Client {colis.client_id}")
        if self.destinataire_repo.get(colis.destinataire_id) is None:
            raise ENTITYNotFoundException(f"Destinataire {colis.destinataire_id}")
        if self.zone_repo.get(colis.zone_id) is None:
            raise ENTITYNotFoundException(f"Zone {colis.zone_id}")
        while self.colis_repo.tracking_number_exists(colis.numero_suivi):
            colis.numero_suivi = uuid4().hex[:12].upper()
        return self.colis_repo.create(colis)

    def get(self, colis_id: int):
        colis = self.colis_repo.get(colis_id)
        if colis is None:
            raise ENTITYNotFoundException(f"Colis {colis_id}")
        return colis

    def get_by_tracking_number(self, numero_suivi: str):
        colis = self.colis_repo.get_by_tracking_number(numero_suivi)
        if colis is None:
            raise ENTITYNotFoundException("Colis")
        return colis

    def get_all(
        self,
        skip: int,
        limit: int,
        statut: ColisStatut | None = None,
        zone_id: int | None = None,
        ville: str | None = None,
        priorite: ColisPriorite | None = None,
        search: str | None = None,
        client_id: int | None = None,
        destinataire_id: int | None = None,
        livreur_id: int | None = None,
    ):
        return self.colis_repo.get_all(
            skip=skip,
            limit=limit,
            statut=statut,
            zone_id=zone_id,
            ville=ville,
            priorite=priorite,
            search=search,
            client_id=client_id,
            destinataire_id=destinataire_id,
            livreur_id=livreur_id,
        )

    def update(self, colis_id: int, fields: dict[str, object]):
        colis = self.get(colis_id)
        client_id = fields.get("client_id")
        if isinstance(client_id, int) and self.client_repo.get(client_id) is None:

            raise ENTITYNotFoundException(f"Client {client_id}")
        
        destinataire_id = fields.get("destinataire_id")
        if (
            isinstance(destinataire_id, int)
            and self.destinataire_repo.get(destinataire_id) is None
        ):
            raise ENTITYNotFoundException(f"Destinataire {destinataire_id}")
        zone_id = fields.get("zone_id")
        if isinstance(zone_id, int):
            if self.zone_repo.get(zone_id) is None:
                raise ENTITYNotFoundException(f"Zone {zone_id}")
            livreur = self.livreur_repo.get(colis.livreur_id) if colis.livreur_id else None
            if livreur is not None and livreur.zone_id != zone_id:
                raise SDMSTAWSILTechException(
                    "Unassign the courier before changing the parcel zone.",
                    status.HTTP_409_CONFLICT,
                )
        return self.colis_repo.update(colis, fields)

    def assign(self, colis_id: int, livreur_id: int):
        colis = self.get(colis_id)
        livreur = self.livreur_repo.get(livreur_id)
        if livreur is None:
            raise ENTITYNotFoundException(f"Livreur {livreur_id}")
        if livreur.zone_id != colis.zone_id:
            raise SDMSTAWSILTechException(
                "The courier and parcel must belong to the same zone.",
                status.HTTP_409_CONFLICT,
            )
        return self.colis_repo.assign(colis, livreur_id)

    def update_status(
        self, colis_id: int, statut: str, commentaire: str | None
    ):
        colis = self.get(colis_id)
        if colis.statut == statut:
            return colis
        return self.colis_repo.update_status(colis, statut, commentaire)

    def delete(self, colis_id: int):
        self.colis_repo.delete(self.get(colis_id))