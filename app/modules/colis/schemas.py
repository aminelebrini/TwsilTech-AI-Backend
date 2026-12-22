from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from app.modules.historique.schemas import HistoriqueResponse

ColisStatut = Literal["cree", "collecte", "en_stock", "en_transit", "livre"]
ColisPriorite = Literal["basse", "normale", "haute"]
ColisSortField = Literal[
    "id",
    "date_creation",
    "date_modification",
    "statut",
    "priorite",
    "poids",
    "ville_destination",
    "numero_suivi",
]
SortOrder = Literal["asc", "desc"]


class ColisCreate(BaseModel):
    description: str = Field(..., min_length=3, max_length=500)
    poids: float = Field(..., gt=0)
    ville_destination: str = Field(..., min_length=2, max_length=100)
    client_id: int | None = Field(default=None, gt=0)
    destinataire_id: int = Field(..., gt=0)
    zone_id: int = Field(..., gt=0)
    priorite: ColisPriorite = "normale"


class ColisUpdate(BaseModel):
    description: str | None = Field(default=None, min_length=3, max_length=500)
    poids: float | None = Field(default=None, gt=0)
    ville_destination: str | None = Field(default=None, min_length=2, max_length=100)
    client_id: int | None = Field(default=None, gt=0)
    destinataire_id: int | None = Field(default=None, gt=0)
    zone_id: int | None = Field(default=None, gt=0)
    priorite: ColisPriorite | None = None
    statut: ColisStatut | None = None
    preuve_livraison: str | None = Field(default=None, max_length=255)
    commentaire: str | None = Field(default=None, max_length=1000)


class ColisStatusUpdate(BaseModel):
    statut: ColisStatut
    commentaire: str | None = Field(default=None, max_length=1000)
    preuve_livraison: str | None = Field(default=None, max_length=255)


class ColisAssign(BaseModel):
    livreur_id: int = Field(..., gt=0)


class ColisResponse(BaseModel):
    id: int
    description: str
    numero_suivi: str
    poids: float
    statut: ColisStatut
    priorite: ColisPriorite
    ville_destination: str
    preuve_livraison: str | None
    client_id: int
    destinataire_id: int
    livreur_id: int | None
    zone_id: int
    zone_nom: str
    date_creation: datetime
    date_modification: datetime | None

    model_config = ConfigDict(from_attributes=True)


class ColisPage(BaseModel):
    items: list[ColisResponse]
    total: int
    skip: int
    limit: int


class ColisTrackingResponse(BaseModel):
    colis: ColisResponse
    historique: list[HistoriqueResponse]
