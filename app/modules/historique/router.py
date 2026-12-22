from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.auth.models import User
from app.modules.auth.security import get_current_user, require_roles
from app.modules.colis.repository import ColisRepository
from app.modules.colis.schemas import ColisStatut
from app.modules.destinataires.repository import DestinataireRepository
from app.modules.historique import mapper
from app.modules.historique.repository import HistoriqueRepository
from app.modules.historique.schemas import (
    HistoriquePage,
    HistoriqueResponse,
    HistoriqueSortField,
    SortOrder,
)
from app.modules.historique.service import HistoriqueService

router = APIRouter(prefix="/historique", tags=["Historique"])


def get_historique_service(db: Session = Depends(get_db)) -> HistoriqueService:
    return HistoriqueService(
        historique_repo=HistoriqueRepository(db),
        colis_repo=ColisRepository(db),
        destinataire_repo=DestinataireRepository(db),
    )


@router.get("/", response_model=HistoriquePage)
def get_historique(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100),
    statut: ColisStatut | None = None,
    colis_id: int | None = Query(default=None, gt=0),
    search: str | None = None,
    sort_by: HistoriqueSortField = "date_statut",
    sort_order: SortOrder = "desc",
    service: HistoriqueService = Depends(get_historique_service),
    _: User = Depends(require_roles("admin")),
) -> HistoriquePage:
    items, total = service.get_all(
        skip=skip,
        limit=limit,
        statut=statut,
        colis_id=colis_id,
        search=search,
        sort_by=sort_by,
        sort_order=sort_order,
    )
    return mapper.to_historique_page(items, total, skip, limit)


@router.get("/colis/{colis_id}", response_model=list[HistoriqueResponse])
def get_historique_for_colis(
    colis_id: int,
    service: HistoriqueService = Depends(get_historique_service),
    current_user: User = Depends(get_current_user),
) -> list[HistoriqueResponse]:
    return [
        mapper.to_historique_response(item)
        for item in service.get_for_colis(colis_id, current_user)
    ]
