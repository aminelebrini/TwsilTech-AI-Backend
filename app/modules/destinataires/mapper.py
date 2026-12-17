from app.modules.destinataires.models import Destinataire
from app.modules.destinataires.schemas import (
    DestinataireCreate,
    DestinataireResponse,
    DestinataireUpdate,
)


def to_destinataire_entity(destinataire: DestinataireCreate):
    return Destinataire(**destinataire.model_dump())


def to_destinataire_update_dict(
    destinataire: DestinataireUpdate,
):
    return destinataire.model_dump(exclude_unset=True, exclude_none=True)


def to_destinataire_response(destinataire: Destinataire):
    return DestinataireResponse.model_validate(destinataire)