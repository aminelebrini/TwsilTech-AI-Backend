from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict

HistoriqueSortField = Literal["id", "date_statut", "statut"]
SortOrder = Literal["asc", "desc"]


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
