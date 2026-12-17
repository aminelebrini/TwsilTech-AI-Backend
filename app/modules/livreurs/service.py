from app.core.exceptions import ENTITYNotFoundException
from app.modules.livreurs.repository import LivreurRepository


class LivreurService:
    def __init__(self, livreur_repository):
        self.livreur_repository = livreur_repository

    def create_livreur(self, livreur_data):
        return self.livreur_repository.create(livreur_data)

    def get_all_livreurs(self, search: str | None = None):
        return self.livreur_repository.get_all(search)

    def get_livreur_by_id(self, livreur_id: int):
        livreur = self.livreur_repository.get(livreur_id)
        if livreur is None:
            raise ENTITYNotFoundException(f"Livreur {livreur_id}")
        return livreur

    def update_livreur(self, livreur_id, livreur_data):
        self.get_livreur_by_id(livreur_id)
        return self.livreur_repository.update(livreur_id, livreur_data)

    def delete_livreur(self, livreur_id):
        self.get_livreur_by_id(livreur_id)
        return self.livreur_repository.delete(livreur_id)