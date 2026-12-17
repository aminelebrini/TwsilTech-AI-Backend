from fastapi import status

from app.core.exceptions import ENTITYNotFoundException, SDMSTAWSILTechException
from app.modules.destinataires.models import Destinataire
from app.modules.destinataires.repository import DestinataireRepository


class DestinataireService:
    def __init__(self, destinataire_repo: DestinataireRepository):
        self.destinataire_repo = destinataire_repo

    def create(self, destinataire: Destinataire):
        return self.destinataire_repo.create(destinataire)

    def get(self, destinataire_id: int):
        destinataire = self.destinataire_repo.get(destinataire_id)
        if destinataire is None:
            raise ENTITYNotFoundException(f"Destinataire {destinataire_id}")
        return destinataire

    def get_all(self, search: str | None = None):
        return self.destinataire_repo.get_all(search)

    def update(
        self, destinataire_id: int, fields: dict[str, object]
    ):
        return self.destinataire_repo.update(self.get(destinataire_id), fields)

    def delete(self, destinataire_id: int):
        destinataire = self.get(destinataire_id)
        if destinataire.colis:
            raise SDMSTAWSILTechException(
                "A recipient with parcels cannot be deleted.",
                status.HTTP_409_CONFLICT,
            )
        self.destinataire_repo.delete(destinataire)