from app.core.exceptions import ENTITYNotFoundException
from app.modules.zones.repository import ZoneRepository


class ZoneService:
    def __init__(self, zone_repository):
        self.zone_repository = zone_repository

    def create_zone(self, zone_data):
        return self.zone_repository.create(zone_data)

    def get_all_zones(self, ):
        return self.zone_repository.get_all()

    def get_zone_by_id(self, zone_id: int):
        zone = self.zone_repository.get(zone_id)
        if not zone:
            raise ENTITYNotFoundException(entity="Zone", entity_id=zone_id)
        return zone

    def update_zone(self, zone_id, zone_data):
        return self.zone_repository.update(zone_id, zone_data)

    def delete_zone(self, zone_id):
        return self.zone_repository.delete(zone_id)