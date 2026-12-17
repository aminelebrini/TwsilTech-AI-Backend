from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.destinataires import mapper
from app.modules.destinataires.repository import DestinataireRepository
from app.modules.destinataires.schemas import (
    DestinataireCreate,
    DestinataireResponse,
    DestinataireUpdate,
)
from app.modules.destinataires.service import DestinataireService

router = APIRouter(prefix="/destinataires", tags=["Destinataires"])


def get_destinataire_service(db: Session = Depends(get_db)):
    return DestinataireService(DestinataireRepository(db))


@router.post("/", response_model=DestinataireResponse, status_code=status.HTTP_201_CREATED)
def create_destinataire(
    destinataire: DestinataireCreate,
    service: DestinataireService = Depends(get_destinataire_service),
):
    entity = mapper.to_destinataire_entity(destinataire)
    return mapper.to_destinataire_response(service.create(entity))


@router.get("/", response_model=list[DestinataireResponse])
def get_destinataires(
    search: str | None = None,
    service: DestinataireService = Depends(get_destinataire_service),
):
    return [
        mapper.to_destinataire_response(destinataire)
        for destinataire in service.get_all(search)
    ]


@router.get("/{destinataire_id}", response_model=DestinataireResponse)
def get_destinataire(
    destinataire_id: int,
    service: DestinataireService = Depends(get_destinataire_service),
):
    return mapper.to_destinataire_response(service.get(destinataire_id))


@router.put("/{destinataire_id}", response_model=DestinataireResponse)
def update_destinataire(
    destinataire_id: int,
    destinataire: DestinataireUpdate,
    service: DestinataireService = Depends(get_destinataire_service),
):
    fields = mapper.to_destinataire_update_dict(destinataire)
    return mapper.to_destinataire_response(service.update(destinataire_id, fields))


@router.delete("/{destinataire_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_destinataire(
    destinataire_id: int,
    service: DestinataireService = Depends(get_destinataire_service),
):
    service.delete(destinataire_id)