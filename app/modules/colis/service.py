from uuid import uuid4

from app.core.exceptions import (
    BadRequestException,
    ENTITYNotFoundException,
    ForbiddenException,
    ValidationException,
)
from app.modules.auth.models import User
from app.modules.clients.repository import ClientRepository
from app.modules.colis import mapper
from app.modules.colis.models import Colis
from app.modules.colis.repository import ColisRepository
from app.modules.colis.schemas import (
    ColisCreate,
    ColisPriorite,
    ColisSortField,
    ColisStatut,
    SortOrder,
)
from app.modules.destinataires.repository import DestinataireRepository
from app.modules.historique.models import HistoriqueLivraison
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

    def create(self, payload: ColisCreate, current_user: User) -> Colis:
        client_id = self._resolve_client_id_for_create(payload.client_id, current_user)
        if self.client_repo.get(client_id) is None:
            raise ENTITYNotFoundException("Client", client_id)
        if self.destinataire_repo.get(payload.destinataire_id) is None:
            raise ENTITYNotFoundException("Destinataire", payload.destinataire_id)
        if self.zone_repo.get(payload.zone_id) is None:
            raise ENTITYNotFoundException("Zone", payload.zone_id)

        numero_suivi = self._generate_unique_tracking_number()
        colis = mapper.to_colis_entity(payload, numero_suivi, client_id)
        colis.statut = "cree"
        colis.historiques.append(
            HistoriqueLivraison(statut="cree", commentaire="Colis créé")
        )
        return self.colis_repo.create(colis)

    def get(self, colis_id: int, current_user: User | None = None) -> Colis:
        colis = self.colis_repo.get(colis_id)
        if colis is None:
            raise ENTITYNotFoundException("Colis", colis_id)
        if current_user is not None:
            self._ensure_can_access_colis(colis, current_user)
        return colis

    def get_by_tracking_number(self, numero_suivi: str) -> Colis:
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
        zone: str | None = None,
        ville: str | None = None,
        priorite: ColisPriorite | None = None,
        search: str | None = None,
        client_id: int | None = None,
        destinataire_id: int | None = None,
        livreur_id: int | None = None,
        sort_by: ColisSortField = "date_creation",
        sort_order: SortOrder = "desc",
        current_user: User | None = None,
    ) -> tuple[list[Colis], int]:
        if current_user is not None:
            client_id, destinataire_id, livreur_id = self._scope_filters_for_user(
                current_user=current_user,
                client_id=client_id,
                destinataire_id=destinataire_id,
                livreur_id=livreur_id,
            )
            if current_user.role == "destinataire" and destinataire_id is None:
                return [], 0
            if current_user.role == "client" and client_id is None:
                return [], 0
            if current_user.role == "livreur" and livreur_id is None:
                return [], 0

        return self.colis_repo.get_all(
            skip=skip,
            limit=limit,
            statut=statut,
            zone_id=zone_id,
            zone=zone,
            ville=ville,
            priorite=priorite,
            search=search,
            client_id=client_id,
            destinataire_id=destinataire_id,
            livreur_id=livreur_id,
            sort_by=sort_by,
            sort_order=sort_order,
        )

    def update(
        self, colis_id: int, fields: dict[str, object], current_user: User
    ) -> Colis:
        colis = self.get(colis_id, current_user)
        if current_user.role == "client":
            if "client_id" in fields and fields["client_id"] != colis.client_id:
                raise ForbiddenException("Clients cannot reassign parcel ownership.")

        client_id = fields.get("client_id")
        if isinstance(client_id, int) and self.client_repo.get(client_id) is None:
            raise ENTITYNotFoundException("Client", client_id)

        destinataire_id = fields.get("destinataire_id")
        if (
            isinstance(destinataire_id, int)
            and self.destinataire_repo.get(destinataire_id) is None
        ):
            raise ENTITYNotFoundException("Destinataire", destinataire_id)

        zone_id = fields.get("zone_id")
        if isinstance(zone_id, int):
            if self.zone_repo.get(zone_id) is None:
                raise ENTITYNotFoundException("Zone", zone_id)
            livreur = (
                self.livreur_repo.get(colis.livreur_id) if colis.livreur_id else None
            )
            if livreur is not None and livreur.zone_id != zone_id:
                raise BadRequestException(
                    "Unassign the courier before changing the parcel zone."
                )

        commentaire = fields.pop("commentaire", None)
        new_statut = fields.pop("statut", None)
        preuve = fields.get("preuve_livraison")
        if isinstance(preuve, str):
            stripped_proof = preuve.strip()
            fields["preuve_livraison"] = stripped_proof or None

        if isinstance(new_statut, str):
            effective_proof = (
                fields["preuve_livraison"]
                if "preuve_livraison" in fields
                else colis.preuve_livraison
            )
            self._validate_delivery_proof(new_statut, effective_proof)

        for field, value in fields.items():
            setattr(colis, field, value)

        if isinstance(new_statut, str) and new_statut != colis.statut:
            colis.statut = new_statut
            colis.historiques.append(
                HistoriqueLivraison(
                    statut=new_statut,
                    commentaire=commentaire if isinstance(commentaire, str) else None,
                )
            )

        return self.colis_repo.save(colis)

    def assign(self, colis_id: int, livreur_id: int) -> Colis:
        colis = self.get(colis_id)
        livreur = self.livreur_repo.get(livreur_id)
        if livreur is None:
            raise ENTITYNotFoundException("Livreur", livreur_id)
        if livreur.zone_id != colis.zone_id:
            raise BadRequestException(
                "The courier and parcel must belong to the same zone."
            )
        colis.livreur_id = livreur_id
        return self.colis_repo.save(colis)

    def update_status(
        self,
        colis_id: int,
        statut: ColisStatut,
        commentaire: str | None,
        preuve_livraison: str | None = None,
        current_user: User | None = None,
    ) -> Colis:
        colis = self.get(colis_id, current_user)
        if (
            current_user is not None
            and current_user.role == "livreur"
            and (
                current_user.livreur is None
                or colis.livreur_id != current_user.livreur.id
            )
        ):
            raise ForbiddenException(
                "Couriers can only update the status of parcels assigned to them."
            )

        normalized_proof = (
            preuve_livraison.strip() if preuve_livraison is not None else None
        )
        effective_proof = (
            normalized_proof if preuve_livraison is not None else colis.preuve_livraison
        )
        self._validate_delivery_proof(statut, effective_proof)

        if preuve_livraison is not None:
            colis.preuve_livraison = normalized_proof or None

        if colis.statut != statut:
            colis.statut = statut
            colis.historiques.append(
                HistoriqueLivraison(statut=statut, commentaire=commentaire)
            )
        return self.colis_repo.save(colis)

    def delete(self, colis_id: int) -> None:
        self.colis_repo.delete(self.get(colis_id))

    def _generate_unique_tracking_number(self) -> str:
        numero_suivi = uuid4().hex[:12].upper()
        while self.colis_repo.tracking_number_exists(numero_suivi):
            numero_suivi = uuid4().hex[:12].upper()
        return numero_suivi

    @staticmethod
    def _validate_delivery_proof(
        statut: str, preuve_livraison: object
    ) -> None:
        if statut == "livre" and (
            not isinstance(preuve_livraison, str) or not preuve_livraison.strip()
        ):
            raise BadRequestException(
                "A non-empty preuve_livraison is required when setting status to 'livre'."
            )

    @staticmethod
    def _resolve_client_id_for_create(
        requested_client_id: int | None, current_user: User
    ) -> int:
        if current_user.role == "client":
            if current_user.client is None:
                raise ForbiddenException("Client profile is not linked to this account.")
            if (
                requested_client_id is not None
                and requested_client_id != current_user.client.id
            ):
                raise ForbiddenException(
                    "Clients can only create parcels for their own profile."
                )
            return current_user.client.id
        if requested_client_id is None:
            raise ValidationException("client_id is required.")
        return requested_client_id

    def _ensure_can_access_colis(self, colis: Colis, current_user: User) -> None:
        if current_user.role == "admin":
            return
        if current_user.role == "client":
            if current_user.client is None or colis.client_id != current_user.client.id:
                raise ForbiddenException()
            return
        if current_user.role == "livreur":
            if (
                current_user.livreur is None
                or colis.livreur_id != current_user.livreur.id
            ):
                raise ForbiddenException()
            return
        if current_user.role == "destinataire":
            dest_id = self._resolve_destinataire_id(current_user)
            if dest_id is None or colis.destinataire_id != dest_id:
                raise ForbiddenException()

    def _scope_filters_for_user(
        self,
        current_user: User,
        client_id: int | None,
        destinataire_id: int | None,
        livreur_id: int | None,
    ) -> tuple[int | None, int | None, int | None]:
        if current_user.role == "admin":
            return client_id, destinataire_id, livreur_id
        if current_user.role == "client":
            own_id = current_user.client.id if current_user.client else None
            if client_id is not None and client_id != own_id:
                raise ForbiddenException()
            return own_id, destinataire_id, livreur_id
        if current_user.role == "livreur":
            own_id = current_user.livreur.id if current_user.livreur else None
            if livreur_id is not None and livreur_id != own_id:
                raise ForbiddenException()
            return client_id, destinataire_id, own_id
        if current_user.role == "destinataire":
            own_id = self._resolve_destinataire_id(current_user)
            if destinataire_id is not None and destinataire_id != own_id:
                raise ForbiddenException()
            return client_id, own_id, livreur_id
        return client_id, destinataire_id, livreur_id

    def _resolve_destinataire_id(self, current_user: User) -> int | None:
        if current_user.destinataire is not None:
            return current_user.destinataire.id
        matched = self.destinataire_repo.get_by_email(current_user.email)
        return matched.id if matched is not None else None
