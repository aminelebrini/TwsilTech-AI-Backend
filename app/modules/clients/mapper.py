from app.modules.clients.models import Client
from app.modules.clients.schemas import (
    ClientCreate,
    ClientPage,
    ClientResponse,
    ClientUpdate,
)


def to_client_entity(client_create: ClientCreate) -> Client:
    return Client(
        nom=client_create.nom,
        prenom=client_create.prenom,
        email=str(client_create.email).casefold(),
        telephone=client_create.telephone,
        adresse=client_create.adresse,
    )


def to_client_update_dict(client_update: ClientUpdate) -> dict[str, object]:
    fields = client_update.model_dump(exclude_unset=True, exclude_none=True)
    if "email" in fields and isinstance(fields["email"], str):
        fields["email"] = fields["email"].casefold()
    return fields


def to_client_response(client: Client) -> ClientResponse:
    return ClientResponse.model_validate(client)


def to_client_page(
    items: list[Client], total: int, skip: int, limit: int
) -> ClientPage:
    return ClientPage(
        items=[to_client_response(client) for client in items],
        total=total,
        skip=skip,
        limit=limit,
    )
