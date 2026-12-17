from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.modules.clients.models import Client


class ClientRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, client: Client):
        self.db.add(client)
        self.db.commit()
        self.db.refresh(client)
        return client

    def get(self, client_id: int):
        return self.db.query(Client).filter(Client.id == client_id).first()

    def get_all(self, search: str | None = None):
        query = self.db.query(Client)
        if search:
            pattern = f"%{search}%"
            query = query.filter(
                or_(
                    Client.nom.ilike(pattern),
                    Client.prenom.ilike(pattern),
                    Client.email.ilike(pattern),
                    Client.telephone.ilike(pattern),
                )
            )
        return query.order_by(Client.id).all()

    def update(self, client: Client, fields: dict[str, object]):
        for field, value in fields.items():
            setattr(client, field, value)
        self.db.commit()
        self.db.refresh(client)
        return client

    def delete(self, client: Client):
        self.db.delete(client)
        self.db.commit()