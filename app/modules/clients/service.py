from fastapi import status
from app.core.exceptions import ENTITYNotFoundException, SDMSTAWSILTechException
from app.modules.clients.models import Client
from app.modules.clients.repository import ClientRepository


class ClientService:
    def __init__(self, client_repo: ClientRepository):
        self.client_repo = client_repo

    def create(self, client: Client):
        return self.client_repo.create(client)

    def get(self, client_id: int):
        client = self.client_repo.get(client_id)
        if client is None:
            raise ENTITYNotFoundException(f"Client {client_id}")
        return client

    def get_all(self, search: str | None = None):
        return self.client_repo.get_all(search)

    def update(self, client_id: int, fields: dict[str, object]):
        return self.client_repo.update(self.get(client_id), fields)

    def delete(self, client_id: int):
        client = self.get(client_id)
        if client.colis:
            raise SDMSTAWSILTechException(
                "A client with parcels cannot be deleted.",
                status.HTTP_409_CONFLICT,
            )
        self.client_repo.delete(client)