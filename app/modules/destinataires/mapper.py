from app.modules.destinataires.models import Destinataire
from app.modules.destinataires.schemas import (
    DestinataireCreate,
    DestinatairePage,
    DestinataireResponse,
    DestinataireUpdate,
)


def to_destinataire_entity(destinataire: DestinataireCreate) -> Destinataire:
    payload = destinataire.model_dump()
    payload["email"] = str(payload["email"]).casefold()
    return Destinataire(**payload)


def to_destinataire_update_dict(
    destinataire: DestinataireUpdate,
) -> dict[str, object]:
    fields = destinataire.model_dump(exclude_unset=True, exclude_none=True)
    if "email" in fields and isinstance(fields["email"], str):
        fields["email"] = fields["email"].casefold()
    return fields


def to_destinataire_response(destinataire: Destinataire) -> DestinataireResponse:
    return DestinataireResponse.model_validate(destinataire)


def to_destinataire_page(
    items: list[Destinataire], total: int, skip: int, limit: int
) -> DestinatairePage:
    return DestinatairePage(
        items=[to_destinataire_response(item) for item in items],
        total=total,
        skip=skip,
        limit=limit,
    )
