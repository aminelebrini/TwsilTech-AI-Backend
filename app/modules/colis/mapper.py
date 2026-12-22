from app.modules.colis.models import Colis
from app.modules.colis.schemas import (
    ColisCreate,
    ColisPage,
    ColisResponse,
    ColisTrackingResponse,
    ColisUpdate,
)
from app.modules.historique.mapper import to_historique_response
from app.modules.historique.models import HistoriqueLivraison


def to_colis_entity(
    colis: ColisCreate, numero_suivi: str, client_id: int
) -> Colis:
    payload = colis.model_dump(exclude={"client_id"})
    return Colis(**payload, client_id=client_id, numero_suivi=numero_suivi)


def to_colis_update_dict(colis: ColisUpdate) -> dict[str, object]:
    return colis.model_dump(exclude_unset=True, exclude_none=True)


def to_colis_response(colis: Colis) -> ColisResponse:
    return ColisResponse(
        id=colis.id,
        description=colis.description,
        numero_suivi=colis.numero_suivi,
        poids=colis.poids,
        statut=colis.statut,
        priorite=colis.priorite,
        ville_destination=colis.ville_destination,
        preuve_livraison=colis.preuve_livraison,
        client_id=colis.client_id,
        destinataire_id=colis.destinataire_id,
        livreur_id=colis.livreur_id,
        zone_id=colis.zone_id,
        zone_nom=colis.zone.nom,
        date_creation=colis.date_creation,
        date_modification=colis.date_modification,
    )


def to_colis_page(
    items: list[Colis], total: int, skip: int, limit: int
) -> ColisPage:
    return ColisPage(
        items=[to_colis_response(item) for item in items],
        total=total,
        skip=skip,
        limit=limit,
    )


def to_colis_tracking_response(
    colis: Colis, historique: list[HistoriqueLivraison]
) -> ColisTrackingResponse:
    return ColisTrackingResponse(
        colis=to_colis_response(colis),
        historique=[to_historique_response(item) for item in historique],
    )
