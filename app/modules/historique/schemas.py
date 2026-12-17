from datetime import datetime

from pydantic import BaseModel, ConfigDict


class HistoriqueResponse(BaseModel):
    id: int
    colis_id: int
    statut: str
    date_statut: datetime
    commentaire: str | None
    data_creation: datetime

    model_config = ConfigDict(from_attributes=True)


class HistoriquePage(BaseModel):
    items: list[HistoriqueResponse]
    total: int
    skip: int
    limit: int