from uuid import uuid4

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.colis import mapper
from app.modules.colis.repository import ColisRepository
from app.modules.colis.schemas import (
    ColisAssign,
    ColisCreate,
    ColisPage,
    ColisPriorite,
    ColisResponse,
    ColisStatut,
    ColisStatusUpdate,
    ColisTrackingResponse,
    ColisUpdate,
)
from app.modules.colis.service import ColisService
from app.modules.clients.repository import ClientRepository
from app.modules.destinataires.repository import DestinataireRepository
from app.modules.historique.repository import HistoriqueRepository
from app.modules.historique.schemas import HistoriqueResponse
from app.modules.livreurs.repository import LivreurRepository
from app.modules.zones.repository import ZoneRepository

router = APIRouter(prefix="/colis", tags=["Colis"])


def get_colis_service(db: Session = Depends(get_db)):
    return ColisService(
        colis_repo=ColisRepository(db),
        client_repo=ClientRepository(db),
        destinataire_repo=DestinataireRepository(db),
        zone_repo=ZoneRepository(db),
        livreur_repo=LivreurRepository(db),
    )


def get_historique_repository(db: Session = Depends(get_db)):
    return HistoriqueRepository(db)


@router.post("/", response_model=ColisResponse, status_code=status.HTTP_201_CREATED)
def create_colis(
    colis: ColisCreate,
    service: ColisService = Depends(get_colis_service),
):
    numero_suivi = uuid4().hex[:12].upper()
    entity = mapper.to_colis_entity(colis, numero_suivi)
    return mapper.to_colis_response(service.create(entity))


@router.get("/", response_model=ColisPage)
def get_colis(
    skip: int = 0,
    limit: int = 10,
    statut: ColisStatut | None = None,
    zone_id: int | None = None,
    ville: str | None = None,
    priorite: ColisPriorite | None = None,
    search: str | None = None,
    service: ColisService = Depends(get_colis_service),
):
    items, total = service.get_all(
        skip=skip,
        limit=limit,
        statut=statut,
        zone_id=zone_id,
        ville=ville,
        priorite=priorite,
        search=search,
    )
    return ColisPage(
        items=[mapper.to_colis_response(item) for item in items],
        total=total,
        skip=skip,
        limit=limit,
    )


@router.get("/client/{client_id}", response_model=ColisPage)
def get_client_colis(
    client_id: int,
    skip: int = 0,
    limit: int = 10,
    statut: ColisStatut | None = None,
    service: ColisService = Depends(get_colis_service),
):
    items, total = service.get_all(
        skip=skip, limit=limit, client_id=client_id, statut=statut
    )
    return ColisPage(
        items=[mapper.to_colis_response(item) for item in items],
        total=total,
        skip=skip,
        limit=limit,
    )


@router.get("/destinataire/{destinataire_id}", response_model=ColisPage)
def get_destinataire_colis(
    destinataire_id: int,
    skip: int = 0,
    limit: int = 10,
    service: ColisService = Depends(get_colis_service),
):
    items, total = service.get_all(
        skip=skip, limit=limit, destinataire_id=destinataire_id
    )
    return ColisPage(
        items=[mapper.to_colis_response(item) for item in items],
        total=total,
        skip=skip,
        limit=limit,
    )


@router.get("/livreur/{livreur_id}", response_model=ColisPage)
def get_livreur_colis(
    livreur_id: int,
    skip: int = 0,
    limit: int = 10,
    service: ColisService = Depends(get_colis_service),
):
    items, total = service.get_all(
        skip=skip, limit=limit, livreur_id=livreur_id
    )
    return ColisPage(
        items=[mapper.to_colis_response(item) for item in items],
        total=total,
        skip=skip,
        limit=limit,
    )


@router.get("/suivi/{numero_suivi}", response_model=ColisTrackingResponse)
def track_colis(
    numero_suivi: str,
    service: ColisService = Depends(get_colis_service),
    historique_repo: HistoriqueRepository = Depends(get_historique_repository),
):
    colis = service.get_by_tracking_number(numero_suivi)
    historique = historique_repo.get_for_colis(colis.id)
    return ColisTrackingResponse(
        colis=mapper.to_colis_response(colis),
        historique=historique,
    )


@router.get("/{colis_id}/historique", response_model=list[HistoriqueResponse])
def get_colis_historique(
    colis_id: int,
    service: ColisService = Depends(get_colis_service),
    historique_repo: HistoriqueRepository = Depends(get_historique_repository),
):
    service.get(colis_id)
    return historique_repo.get_for_colis(colis_id)


@router.get("/{colis_id}", response_model=ColisResponse)
def get_colis_by_id(
    colis_id: int,
    service: ColisService = Depends(get_colis_service),
):
    return mapper.to_colis_response(service.get(colis_id))


@router.put("/{colis_id}", response_model=ColisResponse)
def update_colis(
    colis_id: int,
    colis: ColisUpdate,
    service: ColisService = Depends(get_colis_service),
):
    return mapper.to_colis_response(
        service.update(colis_id, mapper.to_colis_update_dict(colis))
    )


@router.patch("/{colis_id}/affectation", response_model=ColisResponse)
def assign_colis(
    colis_id: int,
    assignment: ColisAssign,
    service: ColisService = Depends(get_colis_service),
):
    return mapper.to_colis_response(service.assign(colis_id, assignment.livreur_id))


@router.patch("/{colis_id}/statut", response_model=ColisResponse)
def update_colis_status(
    colis_id: int,
    update: ColisStatusUpdate,
    service: ColisService = Depends(get_colis_service),
):
    colis = service.update_status(colis_id, update.statut, update.commentaire)
    return mapper.to_colis_response(colis)


@router.delete("/{colis_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_colis(
    colis_id: int,
    service: ColisService = Depends(get_colis_service),
):
    service.delete(colis_id)

