from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.auth.models import User
from app.modules.auth.security import get_current_user, require_roles
from app.modules.zones import mapper
from app.modules.zones.repository import ZoneRepository
from app.modules.zones.schemas import (
    SortOrder,
    ZoneCreate,
    ZonePage,
    ZoneResponse,
    ZoneSortField,
    ZoneUpdate,
)
from app.modules.zones.service import ZoneService

router = APIRouter(
    prefix="/zones",
    tags=["Zones"],
)


def get_zone_service(db: Session = Depends(get_db)) -> ZoneService:
    return ZoneService(ZoneRepository(db))


@router.post("/", response_model=ZoneResponse, status_code=status.HTTP_201_CREATED)
def create_zone(
    zone: ZoneCreate,
    zone_service: ZoneService = Depends(get_zone_service),
    _: User = Depends(require_roles("admin")),
) -> ZoneResponse:
    zone_entity = mapper.to_zone_entity(zone)
    created = zone_service.create_zone(zone_entity)
    return mapper.to_zone_response(created)


@router.put("/{zone_id}", response_model=ZoneResponse)
def update_zone(
    zone_id: int,
    zone_update: ZoneUpdate,
    zone_service: ZoneService = Depends(get_zone_service),
    _: User = Depends(require_roles("admin")),
) -> ZoneResponse:
    fields = mapper.to_zone_update_dict(zone_update)
    updated = zone_service.update_zone(zone_id, fields)
    return mapper.to_zone_response(updated)


@router.get("/{zone_id}", response_model=ZoneResponse)
def get_zone(
    zone_id: int,
    zone_service: ZoneService = Depends(get_zone_service),
    _: User = Depends(get_current_user),
) -> ZoneResponse:
    zone = zone_service.get_zone_by_id(zone_id)
    return mapper.to_zone_response(zone)


@router.get("/", response_model=ZonePage)
def get_all_zones(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100),
    search: str | None = None,
    sort_by: ZoneSortField = "id",
    sort_order: SortOrder = "asc",
    zone_service: ZoneService = Depends(get_zone_service),
    _: User = Depends(get_current_user),
) -> ZonePage:
    items, total = zone_service.get_all_zones(
        skip=skip,
        limit=limit,
        search=search,
        sort_by=sort_by,
        sort_order=sort_order,
    )
    return mapper.to_zone_page(items, total, skip, limit)


@router.delete("/{zone_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_zone(
    zone_id: int,
    zone_service: ZoneService = Depends(get_zone_service),
    _: User = Depends(require_roles("admin")),
) -> None:
    zone_service.delete_zone(zone_id)
