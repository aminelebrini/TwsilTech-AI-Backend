from app.modules.livreurs.models import Livreur
from app.modules.livreurs.schemas import LivreurCreate , LivreurResponse, LivreurUpdate

def to_livreur_entity(livreur: LivreurCreate):
    return Livreur(
        nom=livreur.nom,
        prenom=livreur.prenom,
        email=livreur.email,
        telephone=livreur.telephone,
        vehicule=livreur.vehicule,
        zone_id=livreur.zone_id
    )

def to_livreur_update_dict(livreur: LivreurUpdate):
    update_data = {}
    if livreur.nom is not None:
        update_data["nom"] = livreur.nom
    if livreur.prenom is not None:
        update_data["prenom"] = livreur.prenom
    if livreur.email is not None:
        update_data["email"] = livreur.email
    if livreur.telephone is not None:
        update_data["telephone"] = livreur.telephone
    if livreur.vehicule is not None:
        update_data["vehicule"] = livreur.vehicule
    if livreur.zone_id is not None:
        update_data["zone_id"] = livreur.zone_id
    return update_data

def to_livreur_response(livreur: Livreur):
    return LivreurResponse(
        id=livreur.id,
        nom=livreur.nom,
        prenom=livreur.prenom,
        email=livreur.email,
        telephone=livreur.telephone,
        vehicule=livreur.vehicule,
        zone_id=livreur.zone_id
    )