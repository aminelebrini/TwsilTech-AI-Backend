from app.modules.zones.models import Zone
from app.modules.zones.schemas import ZoneCreate, ZoneUpdate, ZoneResponse

def to_zone_entity(zone_create: ZoneCreate):
    return Zone(
        nom=zone_create.name,
        code_postal=zone_create.code_postal
    )

def to_zone_update_dict(zone_update: ZoneUpdate):
    update_data = {}
    if zone_update.name is not None:
        update_data["nom"] = zone_update.name
    if zone_update.code_postal is not None:
        update_data["code_postal"] = zone_update.code_postal
    return update_data

def to_zone_response(zone: Zone):
    return ZoneResponse(
        id=zone.id,
        name=zone.nom,
        code_postal=zone.code_postal
    )