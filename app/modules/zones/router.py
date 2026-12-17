from fastapi import APIRouter, Depends , status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.modules.zones.service import ZoneService
from app.modules.zones.schemas import ZoneCreate, ZoneUpdate, ZoneResponse
from app.modules.zones.repository import ZoneRepository
from app.modules.zones import mapper

router = APIRouter(
    prefix="/zones",
    tags=["Zones"],
)

def get_zone_service(db: Session = Depends(get_db)):
    zone_repository = ZoneRepository(db)
    return ZoneService(zone_repository)

@router.post("/", response_model=ZoneResponse, status_code=status.HTTP_201_CREATED)
def create_zone(zone: ZoneCreate, zone_service: ZoneService = Depends(get_zone_service)):
    zone_entity = mapper.to_zone_entity(zone)
    zone_create = zone_service.create_zone(zone_entity)
    return mapper.to_zone_response(zone_create)

@router.put("/{zone_id}", response_model=ZoneResponse)
def update_zone(zone_id: int, zone_update: ZoneUpdate, zone_service: ZoneService = Depends(get_zone_service)):
    zone_entity = mapper.to_zone_update_dict(zone_update)
    updated_zone = zone_service.update_zone(zone_id, zone_entity)
    return mapper.to_zone_response(updated_zone)

@router.get("/{zone_id}", response_model=ZoneResponse)
def get_zone(zone_id: int, zone_service: ZoneService = Depends(get_zone_service)):
    zone = zone_service.get_zone_by_id(zone_id)
    return mapper.to_zone_response(zone)


@router.get("/", response_model=list[ZoneResponse])
def get_all_zones(zone_service: ZoneService = Depends(get_zone_service)):
    zones = zone_service.get_all_zones()
    return [mapper.to_zone_response(zone) for zone in zones]


@router.delete("/{zone_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_zone(zone_id: int, zone_service: ZoneService = Depends(get_zone_service)):
    zone_service.delete_zone(zone_id)
