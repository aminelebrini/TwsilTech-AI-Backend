from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.modules.livreurs.service import LivreurService
from app.modules.livreurs.schemas import LivreurCreate, LivreurUpdate, LivreurResponse
from app.modules.livreurs.repository import LivreurRepository
from app.modules.livreurs import mapper

router = APIRouter(
    prefix="/livreur",
    tags=["Livreurs"],
)

def get_livreur_service(db: Session = Depends(get_db)):
    zone_repository = LivreurRepository(db)
    return LivreurService(zone_repository)

@router.post("/create_livreur", response_model=LivreurResponse, status_code=status.HTTP_201_CREATED)
def create_livreur(livreur: LivreurCreate, livreur_service: LivreurService = Depends(get_livreur_service)):
    livreur_entity = mapper.to_livreur_entity(livreur)
    livreur_create = livreur_service.create_livreur(livreur_entity)
    return mapper.to_livreur_response(livreur_create)

@router.put("/update_livreur/{livreur_id}", response_model=LivreurResponse)
def update_livreur(livreur_id: int, livreur_update: LivreurUpdate, livreur_service: LivreurService = Depends(get_livreur_service)):
    livreur_entity = mapper.to_livreur_update_dict(livreur_update)
    updated_livreur = livreur_service.update_livreur(livreur_id, livreur_entity)
    return mapper.to_livreur_response(updated_livreur)

@router.get("/livreurs", response_model=list[LivreurResponse])
def get_all_livreurs(
    search: str | None = None,
    livreur_service: LivreurService = Depends(get_livreur_service),
):
    livreurs = livreur_service.get_all_livreurs(search)
    return [mapper.to_livreur_response(livreur) for livreur in livreurs]

@router.get("/livreur/{livreur_id}", response_model=LivreurResponse)
def get_livreur(livreur_id: int, livreur_service: LivreurService = Depends(get_livreur_service)):
    livreur = livreur_service.get_livreur_by_id(livreur_id)
    return mapper.to_livreur_response(livreur)

@router.delete("/delete_livreur/{livreur_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_livreur(livreur_id: int, livreur_service: LivreurService = Depends(get_livreur_service)):
    livreur_service.delete_livreur(livreur_id)