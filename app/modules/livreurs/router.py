from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.auth.models import User
from app.modules.auth.security import require_roles
from app.modules.livreurs import mapper
from app.modules.livreurs.repository import LivreurRepository
from app.modules.livreurs.schemas import (
    LivreurCreate,
    LivreurPage,
    LivreurResponse,
    LivreurSortField,
    LivreurUpdate,
    SortOrder,
)
from app.modules.livreurs.service import LivreurService
from app.modules.zones.repository import ZoneRepository

router = APIRouter(
    prefix="/livreur",
    tags=["Livreurs"],
)


def get_livreur_service(db: Session = Depends(get_db)) -> LivreurService:
    return LivreurService(
        livreur_repository=LivreurRepository(db),
        zone_repository=ZoneRepository(db),
    )


@router.post(
    "/create_livreur",
    response_model=LivreurResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_livreur(
    livreur: LivreurCreate,
    livreur_service: LivreurService = Depends(get_livreur_service),
    _: User = Depends(require_roles("admin")),
) -> LivreurResponse:
    livreur_entity = mapper.to_livreur_entity(livreur)
    created = livreur_service.create_livreur(livreur_entity)
    return mapper.to_livreur_response(created)


@router.put("/update_livreur/{livreur_id}", response_model=LivreurResponse)
def update_livreur(
    livreur_id: int,
    livreur_update: LivreurUpdate,
    livreur_service: LivreurService = Depends(get_livreur_service),
    current_user: User = Depends(require_roles("admin", "livreur")),
) -> LivreurResponse:
    fields = mapper.to_livreur_update_dict(livreur_update)
    updated = livreur_service.update_livreur(livreur_id, fields, current_user)
    return mapper.to_livreur_response(updated)


@router.get("/livreurs", response_model=LivreurPage)
def get_all_livreurs(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100),
    search: str | None = None,
    zone_id: int | None = Query(default=None, gt=0),
    zone: str | None = None,
    sort_by: LivreurSortField = "id",
    sort_order: SortOrder = "asc",
    livreur_service: LivreurService = Depends(get_livreur_service),
    _: User = Depends(require_roles("admin")),
) -> LivreurPage:
    items, total = livreur_service.get_all_livreurs(
        skip=skip,
        limit=limit,
        search=search,
        zone_id=zone_id,
        zone=zone,
        sort_by=sort_by,
        sort_order=sort_order,
    )
    return mapper.to_livreur_page(items, total, skip, limit)


@router.get("/livreur/{livreur_id}", response_model=LivreurResponse)
def get_livreur(
    livreur_id: int,
    livreur_service: LivreurService = Depends(get_livreur_service),
    current_user: User = Depends(require_roles("admin", "livreur")),
) -> LivreurResponse:
    livreur = livreur_service.get_livreur_by_id(livreur_id, current_user)
    return mapper.to_livreur_response(livreur)


@router.delete("/delete_livreur/{livreur_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_livreur(
    livreur_id: int,
    livreur_service: LivreurService = Depends(get_livreur_service),
    _: User = Depends(require_roles("admin")),
) -> None:
    livreur_service.delete_livreur(livreur_id)
