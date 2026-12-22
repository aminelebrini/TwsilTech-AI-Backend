from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.auth.models import User
from app.modules.auth.security import require_roles
from app.modules.destinataires import mapper
from app.modules.destinataires.repository import DestinataireRepository
from app.modules.destinataires.schemas import (
    DestinataireCreate,
    DestinatairePage,
    DestinataireResponse,
    DestinataireSortField,
    DestinataireUpdate,
    SortOrder,
)
from app.modules.destinataires.service import DestinataireService

router = APIRouter(prefix="/destinataires", tags=["Destinataires"])


def get_destinataire_service(
    db: Session = Depends(get_db),
) -> DestinataireService:
    return DestinataireService(DestinataireRepository(db))


@router.post(
    "/",
    response_model=DestinataireResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_destinataire(
    destinataire: DestinataireCreate,
    service: DestinataireService = Depends(get_destinataire_service),
    _: User = Depends(require_roles("admin", "client")),
) -> DestinataireResponse:
    entity = mapper.to_destinataire_entity(destinataire)
    return mapper.to_destinataire_response(service.create(entity))


@router.get("/", response_model=DestinatairePage)
def get_destinataires(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100),
    search: str | None = None,
    sort_by: DestinataireSortField = "id",
    sort_order: SortOrder = "asc",
    service: DestinataireService = Depends(get_destinataire_service),
    _: User = Depends(require_roles("admin", "client")),
) -> DestinatairePage:
    items, total = service.get_all(
        skip=skip,
        limit=limit,
        search=search,
        sort_by=sort_by,
        sort_order=sort_order,
    )
    return mapper.to_destinataire_page(items, total, skip, limit)


@router.get("/{destinataire_id}", response_model=DestinataireResponse)
def get_destinataire(
    destinataire_id: int,
    service: DestinataireService = Depends(get_destinataire_service),
    current_user: User = Depends(
        require_roles("admin", "client", "livreur", "destinataire")
    ),
) -> DestinataireResponse:
    return mapper.to_destinataire_response(
        service.get(destinataire_id, current_user)
    )


@router.put("/{destinataire_id}", response_model=DestinataireResponse)
def update_destinataire(
    destinataire_id: int,
    destinataire: DestinataireUpdate,
    service: DestinataireService = Depends(get_destinataire_service),
    current_user: User = Depends(require_roles("admin", "destinataire")),
) -> DestinataireResponse:
    fields = mapper.to_destinataire_update_dict(destinataire)
    return mapper.to_destinataire_response(
        service.update(destinataire_id, fields, current_user)
    )


@router.delete("/{destinataire_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_destinataire(
    destinataire_id: int,
    service: DestinataireService = Depends(get_destinataire_service),
    _: User = Depends(require_roles("admin")),
) -> None:
    service.delete(destinataire_id)
