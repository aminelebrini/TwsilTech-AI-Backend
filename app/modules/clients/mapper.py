from app.modules.clients.models import Client
from app.modules.clients.schemas import ClientCreate, ClientResponse, ClientUpdate


def to_client_entity(client_create: ClientCreate):
    return Client(
        nom=client_create.nom,
        prenom=client_create.prenom,
        email=client_create.email,
        telephone=client_create.telephone,
        adresse=client_create.adresse,
    )


def to_client_update_dict(client_update: ClientUpdate):
    return client_update.model_dump(exclude_unset=True)


def to_client_response(client: Client):
    return ClientResponse.model_validate(client)