from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.modules.destinataires.models import Destinataire


class DestinataireRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, destinataire: Destinataire):
        self.db.add(destinataire)
        self.db.commit()
        self.db.refresh(destinataire)
        return destinataire

    def get(self, destinataire_id: int):
        return (
            self.db.query(Destinataire)
            .filter(Destinataire.id == destinataire_id)
            .first()
        )

    def get_all(self, search: str | None = None):
        query = self.db.query(Destinataire)
        if search:
            pattern = f"%{search}%"
            query = query.filter(
                or_(
                    Destinataire.nom.ilike(pattern),
                    Destinataire.prenom.ilike(pattern),
                    Destinataire.email.ilike(pattern),
                    Destinataire.telephone.ilike(pattern),
                )
            )
        return query.order_by(Destinataire.id).all()

    def update(
        self, destinataire: Destinataire, fields: dict[str, object]
    ):
        for field, value in fields.items():
            setattr(destinataire, field, value)
        self.db.commit()
        self.db.refresh(destinataire)
        return destinataire

    def delete(self, destinataire: Destinataire):
        self.db.delete(destinataire)
        self.db.commit()