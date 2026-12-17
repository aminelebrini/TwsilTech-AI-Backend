from app.modules.colis.models import Colis
from app.modules.colis.schemas import (
    ColisCreate,
    ColisResponse,
    ColisUpdate,
)


def to_colis_entity(colis: ColisCreate, numero_suivi: str):
    return Colis(**colis.model_dump(), numero_suivi=numero_suivi)


def to_colis_update_dict(colis: ColisUpdate):
    return colis.model_dump(exclude_unset=True, exclude_none=True)


def to_colis_response(colis: Colis):
    return ColisResponse(
        id=colis.id,
        description=colis.description,
        numero_suivi=colis.numero_suivi,
        poids=colis.poids,
        statut=colis.statut,
        priorite=colis.priorite,
        client_id=colis.client_id,
        destinataire_id=colis.destinataire_id,
        livreur_id=colis.livreur_id,
        zone_id=colis.zone_id,
        zone_nom=colis.zone.nom,
        date_creation=colis.date_creation,
        date_modification=colis.date_modification,
    )