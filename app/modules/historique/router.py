from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.colis.repository import ColisRepository
from app.modules.historique import mapper
from app.modules.historique.repository import HistoriqueRepository
from app.modules.historique.schemas import (
    HistoriquePage,
    HistoriqueResponse,
)
from app.modules.historique.service import HistoriqueService

router = APIRouter(prefix="/historique", tags=["Historique"])


def get_historique_service(db: Session = Depends(get_db)):
    return HistoriqueService(HistoriqueRepository(db), ColisRepository(db))


@router.get("/", response_model=HistoriquePage)
def get_historique(
    skip: int = 0,
    limit: int = 10,
    service: HistoriqueService = Depends(get_historique_service),
):
    items, total = service.get_all(skip, limit)
    return HistoriquePage(
        items=[mapper.to_historique_response(item) for item in items],
        total=total,
        skip=skip,
        limit=limit,
    )


@router.get("/colis/{colis_id}", response_model=list[HistoriqueResponse])
def get_historique_for_colis(
    colis_id: int,
    service: HistoriqueService = Depends(get_historique_service),
):
    return [
        mapper.to_historique_response(item)
        for item in service.get_for_colis(colis_id)
    ]