from app.core.exceptions import ConflictException, ENTITYNotFoundException
from app.modules.zones.models import Zone
from app.modules.zones.repository import ZoneRepository
from app.modules.zones.schemas import SortOrder, ZoneSortField


class ZoneService:
    def __init__(self, zone_repository: ZoneRepository):
        self.zone_repository = zone_repository

    def create_zone(self, zone_data: Zone) -> Zone:
        return self.zone_repository.create(zone_data)

    def get_all_zones(
        self,
        skip: int = 0,
        limit: int = 10,
        search: str | None = None,
        sort_by: ZoneSortField = "id",
        sort_order: SortOrder = "asc",
    ) -> tuple[list[Zone], int]:
        return self.zone_repository.get_all(
            skip=skip,
            limit=limit,
            search=search,
            sort_by=sort_by,
            sort_order=sort_order,
        )

    def get_zone_by_id(self, zone_id: int) -> Zone:
        zone = self.zone_repository.get(zone_id)
        if zone is None:
            raise ENTITYNotFoundException("Zone", zone_id)
        return zone

    def update_zone(self, zone_id: int, zone_data: dict[str, object]) -> Zone:
        zone = self.get_zone_by_id(zone_id)
        return self.zone_repository.update(zone, zone_data)

    def delete_zone(self, zone_id: int) -> None:
        zone = self.get_zone_by_id(zone_id)
        if zone.livreurs or zone.colis:
            raise ConflictException(
                "A zone linked to couriers or parcels cannot be deleted."
            )
        self.zone_repository.delete(zone)
