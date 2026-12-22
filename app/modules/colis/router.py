from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.auth.models import User
from app.modules.auth.security import get_current_user, require_roles
from app.modules.clients.repository import ClientRepository
from app.modules.colis import mapper
from app.modules.colis.repository import ColisRepository
from app.modules.colis.schemas import (
    ColisAssign,
    ColisCreate,
    ColisPage,
    ColisPriorite,
    ColisResponse,
    ColisSortField,
    ColisStatut,
    ColisStatusUpdate,
    ColisTrackingResponse,
    ColisUpdate,
    SortOrder,
)
from app.modules.colis.service import ColisService
from app.modules.destinataires.repository import DestinataireRepository
from app.modules.historique import mapper as historique_mapper
from app.modules.historique.repository import HistoriqueRepository
from app.modules.historique.schemas import HistoriqueResponse
from app.modules.historique.service import HistoriqueService
from app.modules.livreurs.repository import LivreurRepository
from app.modules.zones.repository import ZoneRepository

router = APIRouter(prefix="/colis", tags=["Colis"])


def get_colis_service(db: Session = Depends(get_db)) -> ColisService:
    return ColisService(
        colis_repo=ColisRepository(db),
        client_repo=ClientRepository(db),
        destinataire_repo=DestinataireRepository(db),
        zone_repo=ZoneRepository(db),
        livreur_repo=LivreurRepository(db),
    )


def get_historique_service(db: Session = Depends(get_db)) -> HistoriqueService:
    return HistoriqueService(
        historique_repo=HistoriqueRepository(db),
        colis_repo=ColisRepository(db),
        destinataire_repo=DestinataireRepository(db),
    )


@router.post("/", response_model=ColisResponse, status_code=status.HTTP_201_CREATED)
def create_colis(
    colis: ColisCreate,
    service: ColisService = Depends(get_colis_service),
    current_user: User = Depends(require_roles("admin", "client")),
) -> ColisResponse:
    return mapper.to_colis_response(service.create(colis, current_user))


@router.get("/", response_model=ColisPage)
def get_colis(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100),
    statut: ColisStatut | None = None,
    zone_id: int | None = Query(default=None, gt=0),
    zone: str | None = None,
    ville: str | None = None,
    priorite: ColisPriorite | None = None,
    search: str | None = None,
    sort_by: ColisSortField = "date_creation",
    sort_order: SortOrder = "desc",
    service: ColisService = Depends(get_colis_service),
    current_user: User = Depends(get_current_user),
) -> ColisPage:
    items, total = service.get_all(
        skip=skip,
        limit=limit,
        statut=statut,
        zone_id=zone_id,
        zone=zone,
        ville=ville,
        priorite=priorite,
        search=search,
        sort_by=sort_by,
        sort_order=sort_order,
        current_user=current_user,
    )
    return mapper.to_colis_page(items, total, skip, limit)


@router.get("/client/{client_id}", response_model=ColisPage)
def get_client_colis(
    client_id: int,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100),
    statut: ColisStatut | None = None,
    priorite: ColisPriorite | None = None,
    search: str | None = None,
    sort_by: ColisSortField = "date_creation",
    sort_order: SortOrder = "desc",
    service: ColisService = Depends(get_colis_service),
    current_user: User = Depends(require_roles("admin", "client")),
) -> ColisPage:
    items, total = service.get_all(
        skip=skip,
        limit=limit,
        client_id=client_id,
        statut=statut,
        priorite=priorite,
        search=search,
        sort_by=sort_by,
        sort_order=sort_order,
        current_user=current_user,
    )
    return mapper.to_colis_page(items, total, skip, limit)


@router.get("/destinataire/{destinataire_id}", response_model=ColisPage)
def get_destinataire_colis(
    destinataire_id: int,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100),
    statut: ColisStatut | None = None,
    priorite: ColisPriorite | None = None,
    search: str | None = None,
    sort_by: ColisSortField = "date_creation",
    sort_order: SortOrder = "desc",
    service: ColisService = Depends(get_colis_service),
    current_user: User = Depends(require_roles("admin", "destinataire")),
) -> ColisPage:
    items, total = service.get_all(
        skip=skip,
        limit=limit,
        destinataire_id=destinataire_id,
        statut=statut,
        priorite=priorite,
        search=search,
        sort_by=sort_by,
        sort_order=sort_order,
        current_user=current_user,
    )
    return mapper.to_colis_page(items, total, skip, limit)


@router.get("/livreur/{livreur_id}", response_model=ColisPage)
def get_livreur_colis(
    livreur_id: int,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100),
    statut: ColisStatut | None = None,
    priorite: ColisPriorite | None = None,
    zone_id: int | None = Query(default=None, gt=0),
    search: str | None = None,
    sort_by: ColisSortField = "date_creation",
    sort_order: SortOrder = "desc",
    service: ColisService = Depends(get_colis_service),
    current_user: User = Depends(require_roles("admin", "livreur")),
) -> ColisPage:
    items, total = service.get_all(
        skip=skip,
        limit=limit,
        livreur_id=livreur_id,
        statut=statut,
        priorite=priorite,
        zone_id=zone_id,
        search=search,
        sort_by=sort_by,
        sort_order=sort_order,
        current_user=current_user,
    )
    return mapper.to_colis_page(items, total, skip, limit)


@router.get("/suivi/{numero_suivi}", response_model=ColisTrackingResponse)
def track_colis(
    numero_suivi: str,
    service: ColisService = Depends(get_colis_service),
    historique_service: HistoriqueService = Depends(get_historique_service),
) -> ColisTrackingResponse:
    colis = service.get_by_tracking_number(numero_suivi)
    historique = historique_service.get_for_colis(colis.id)
    return mapper.to_colis_tracking_response(colis, historique)


@router.get("/suivi/{numero_suivi}/historique", response_model=list[HistoriqueResponse])
def track_colis_historique(
    numero_suivi: str,
    service: ColisService = Depends(get_colis_service),
    historique_service: HistoriqueService = Depends(get_historique_service),
) -> list[HistoriqueResponse]:
    colis = service.get_by_tracking_number(numero_suivi)
    return [
        historique_mapper.to_historique_response(item)
        for item in historique_service.get_for_colis(colis.id)
    ]


@router.get("/{colis_id}/historique", response_model=list[HistoriqueResponse])
def get_colis_historique(
    colis_id: int,
    historique_service: HistoriqueService = Depends(get_historique_service),
    current_user: User = Depends(get_current_user),
) -> list[HistoriqueResponse]:
    return [
        historique_mapper.to_historique_response(item)
        for item in historique_service.get_for_colis(colis_id, current_user)
    ]


@router.get("/{colis_id}", response_model=ColisResponse)
def get_colis_by_id(
    colis_id: int,
    service: ColisService = Depends(get_colis_service),
    current_user: User = Depends(get_current_user),
) -> ColisResponse:
    return mapper.to_colis_response(service.get(colis_id, current_user))


@router.put("/{colis_id}", response_model=ColisResponse)
def update_colis(
    colis_id: int,
    colis: ColisUpdate,
    service: ColisService = Depends(get_colis_service),
    current_user: User = Depends(require_roles("admin", "client")),
) -> ColisResponse:
    return mapper.to_colis_response(
        service.update(colis_id, mapper.to_colis_update_dict(colis), current_user)
    )


@router.patch("/{colis_id}/affectation", response_model=ColisResponse)
def assign_colis(
    colis_id: int,
    assignment: ColisAssign,
    service: ColisService = Depends(get_colis_service),
    _: User = Depends(require_roles("admin")),
) -> ColisResponse:
    return mapper.to_colis_response(service.assign(colis_id, assignment.livreur_id))


@router.patch("/{colis_id}/statut", response_model=ColisResponse)
def update_colis_status(
    colis_id: int,
    update: ColisStatusUpdate,
    service: ColisService = Depends(get_colis_service),
    current_user: User = Depends(require_roles("admin", "livreur")),
) -> ColisResponse:
    colis = service.update_status(
        colis_id=colis_id,
        statut=update.statut,
        commentaire=update.commentaire,
        preuve_livraison=update.preuve_livraison,
        current_user=current_user,
    )
    return mapper.to_colis_response(colis)


@router.delete("/{colis_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_colis(
    colis_id: int,
    service: ColisService = Depends(get_colis_service),
    _: User = Depends(require_roles("admin")),
) -> None:
    service.delete(colis_id)
