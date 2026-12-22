from app.core.exceptions import (
    ConflictException,
    ENTITYNotFoundException,
    ForbiddenException,
)
from app.modules.auth.models import User
from app.modules.clients.models import Client
from app.modules.clients.repository import ClientRepository
from app.modules.clients.schemas import ClientSortField, SortOrder


class ClientService:
    def __init__(self, client_repo: ClientRepository):
        self.client_repo = client_repo

    def create(self, client: Client) -> Client:
        return self.client_repo.create(client)

    def get(self, client_id: int, current_user: User | None = None) -> Client:
        client = self.client_repo.get(client_id)
        if client is None:
            raise ENTITYNotFoundException("Client", client_id)
        if (
            current_user is not None
            and current_user.role == "client"
            and (current_user.client is None or current_user.client.id != client_id)
        ):
            raise ForbiddenException()
        return client

    def get_all(
        self,
        skip: int = 0,
        limit: int = 10,
        search: str | None = None,
        sort_by: ClientSortField = "id",
        sort_order: SortOrder = "asc",
    ) -> tuple[list[Client], int]:
        return self.client_repo.get_all(
            skip=skip,
            limit=limit,
            search=search,
            sort_by=sort_by,
            sort_order=sort_order,
        )

    def update(
        self,
        client_id: int,
        fields: dict[str, object],
        current_user: User | None = None,
    ) -> Client:
        client = self.get(client_id, current_user)
        return self.client_repo.update(client, fields)

    def delete(self, client_id: int) -> None:
        client = self.get(client_id)
        if client.colis:
            raise ConflictException("A client with parcels cannot be deleted.")
        self.client_repo.delete(client)
