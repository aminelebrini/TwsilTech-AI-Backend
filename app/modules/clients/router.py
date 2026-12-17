from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.clients.models import Client
from app.modules.clients import mapper
from app.modules.clients.repository import ClientRepository
from app.modules.clients.schemas import ClientCreate, ClientResponse, ClientUpdate
from app.modules.clients.service import ClientService

router = APIRouter(prefix="/clients", tags=["Clients"])


def get_client_service(db: Session = Depends(get_db)):
    return ClientService(ClientRepository(db))


@router.post("/", response_model=ClientResponse, status_code=status.HTTP_201_CREATED)
def create_client(
    client: ClientCreate,
    service: ClientService = Depends(get_client_service),
):
    entity = mapper.to_client_entity(client)
    return mapper.to_client_response(service.create(entity))


@router.get("/", response_model=list[ClientResponse])
def get_clients(
    search: str | None = None,
    service: ClientService = Depends(get_client_service),
):
    return [ClientResponse.model_validate(client) for client in service.get_all(search)]


@router.get("/{client_id}", response_model=ClientResponse)
def get_client(
    client_id: int,
    service: ClientService = Depends(get_client_service),
):
    return ClientResponse.model_validate(service.get(client_id))


@router.put("/{client_id}", response_model=ClientResponse)
def update_client(
    client_id: int,
    client: ClientUpdate,
    service: ClientService = Depends(get_client_service),
):
    fields = client.model_dump(exclude_unset=True, exclude_none=True)
    return ClientResponse.model_validate(service.update(client_id, fields))


@router.delete("/{client_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_client(
    client_id: int,
    service: ClientService = Depends(get_client_service),
):
    service.delete(client_id)