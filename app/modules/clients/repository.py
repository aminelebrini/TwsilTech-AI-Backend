from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from app.modules.clients.models import Client
from app.modules.clients.schemas import ClientSortField, SortOrder

SORT_COLUMNS = {
    "id": Client.id,
    "nom": Client.nom,
    "prenom": Client.prenom,
    "email": Client.email,
}


class ClientRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, client: Client) -> Client:
        self.db.add(client)
        self.db.commit()
        self.db.refresh(client)
        return client

    def get(self, client_id: int) -> Client | None:
        return self.db.query(Client).filter(Client.id == client_id).first()

    def get_by_email(self, email: str) -> Client | None:
        return (
            self.db.query(Client)
            .filter(func.lower(Client.email) == email.casefold())
            .first()
        )

    def get_by_telephone(self, telephone: str) -> Client | None:
        return (
            self.db.query(Client).filter(Client.telephone == telephone).first()
        )

    def get_all(
        self,
        skip: int = 0,
        limit: int = 10,
        search: str | None = None,
        sort_by: ClientSortField = "id",
        sort_order: SortOrder = "asc",
    ) -> tuple[list[Client], int]:
        query = self.db.query(Client)
        if search:
            pattern = f"%{search}%"
            query = query.filter(
                or_(
                    Client.nom.ilike(pattern),
                    Client.prenom.ilike(pattern),
                    Client.email.ilike(pattern),
                    Client.telephone.ilike(pattern),
                    Client.adresse.ilike(pattern),
                )
            )
        total = query.count()
        sort_column = SORT_COLUMNS[sort_by]
        order_expr = sort_column.asc() if sort_order == "asc" else sort_column.desc()
        items = (
            query.order_by(order_expr, Client.id.asc())
            .offset(skip)
            .limit(limit)
            .all()
        )
        return items, total

    def update(self, client: Client, fields: dict[str, object]) -> Client:
        for field, value in fields.items():
            setattr(client, field, value)
        self.db.commit()
        self.db.refresh(client)
        return client

    def delete(self, client: Client) -> None:
        self.db.delete(client)
        self.db.commit()
