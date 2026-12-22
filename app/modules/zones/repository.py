from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.modules.zones.models import Zone
from app.modules.zones.schemas import SortOrder, ZoneSortField

SORT_COLUMNS = {
    "id": Zone.id,
    "nom": Zone.nom,
    "code_postal": Zone.code_postal,
}


class ZoneRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, zone: Zone) -> Zone:
        self.db.add(zone)
        self.db.commit()
        self.db.refresh(zone)
        return zone

    def get_all(
        self,
        skip: int = 0,
        limit: int = 10,
        search: str | None = None,
        sort_by: ZoneSortField = "id",
        sort_order: SortOrder = "asc",
    ) -> tuple[list[Zone], int]:
        query = self.db.query(Zone)
        if search:
            pattern = f"%{search}%"
            query = query.filter(
                or_(
                    Zone.nom.ilike(pattern),
                    Zone.code_postal.ilike(pattern),
                )
            )
        total = query.count()
        sort_column = SORT_COLUMNS[sort_by]
        order_expr = sort_column.asc() if sort_order == "asc" else sort_column.desc()
        items = (
            query.order_by(order_expr, Zone.id.asc())
            .offset(skip)
            .limit(limit)
            .all()
        )
        return items, total

    def get(self, zone_id: int) -> Zone | None:
        return self.db.query(Zone).filter(Zone.id == zone_id).first()

    def update(self, zone: Zone, zone_data: dict[str, object]) -> Zone:
        for key, value in zone_data.items():
            setattr(zone, key, value)
        self.db.commit()
        self.db.refresh(zone)
        return zone

    def delete(self, zone: Zone) -> None:
        self.db.delete(zone)
        self.db.commit()
