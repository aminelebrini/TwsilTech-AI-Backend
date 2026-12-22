from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.auth.models import User
from app.modules.auth.security import require_roles
from app.modules.clients import mapper
from app.modules.clients.repository import ClientRepository
from app.modules.clients.schemas import (
    ClientCreate,
    ClientPage,
    ClientResponse,
    ClientSortField,
    ClientUpdate,
    SortOrder,
)
from app.modules.clients.service import ClientService

router = APIRouter(prefix="/clients", tags=["Clients"])


def get_client_service(db: Session = Depends(get_db)) -> ClientService:
    return ClientService(ClientRepository(db))


@router.post("/", response_model=ClientResponse, status_code=status.HTTP_201_CREATED)
def create_client(
    client: ClientCreate,
    service: ClientService = Depends(get_client_service),
    _: User = Depends(require_roles("admin")),
) -> ClientResponse:
    entity = mapper.to_client_entity(client)
    return mapper.to_client_response(service.create(entity))


@router.get("/", response_model=ClientPage)
def get_clients(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100),
    search: str | None = None,
    sort_by: ClientSortField = "id",
    sort_order: SortOrder = "asc",
    service: ClientService = Depends(get_client_service),
    _: User = Depends(require_roles("admin")),
) -> ClientPage:
    items, total = service.get_all(
        skip=skip,
        limit=limit,
        search=search,
        sort_by=sort_by,
        sort_order=sort_order,
    )
    return mapper.to_client_page(items, total, skip, limit)


@router.get("/{client_id}", response_model=ClientResponse)
def get_client(
    client_id: int,
    service: ClientService = Depends(get_client_service),
    current_user: User = Depends(require_roles("admin", "client")),
) -> ClientResponse:
    return mapper.to_client_response(service.get(client_id, current_user))


@router.put("/{client_id}", response_model=ClientResponse)
def update_client(
    client_id: int,
    client: ClientUpdate,
    service: ClientService = Depends(get_client_service),
    current_user: User = Depends(require_roles("admin", "client")),
) -> ClientResponse:
    fields = mapper.to_client_update_dict(client)
    return mapper.to_client_response(service.update(client_id, fields, current_user))


@router.delete("/{client_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_client(
    client_id: int,
    service: ClientService = Depends(get_client_service),
    _: User = Depends(require_roles("admin")),
) -> None:
    service.delete(client_id)
