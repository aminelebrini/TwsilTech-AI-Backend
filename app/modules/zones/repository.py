from app.modules.zones.models import Zone


class ZoneRepository:
    def __init__(self, db):
        self.db = db

    def create(self, zone_data):
        self.db.add(zone_data)
        self.db.commit()
        self.db.refresh(zone_data)
        return zone_data

    def get_all(self):
        return self.db.query(Zone).all()

    def get(self, zone_id):
        return self.db.query(Zone).filter(Zone.id == zone_id).first()

    def update(self , zone_id, zone_data):
        zone = self.get(zone_id)

        if not zone:
            return None

        for key, value in zone_data.items():
            setattr(zone, key, value)

        self.db.commit()
        self.db.refresh(zone)

        return zone

    def delete(self, zone_id):
        zone = self.get(zone_id)

        if not zone:
            return None

        self.db.delete(zone)
        self.db.commit()

        return zone
