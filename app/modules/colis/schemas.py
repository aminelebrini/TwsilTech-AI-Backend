from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from app.modules.historique.schemas import HistoriqueResponse

ColisStatut = Literal["CREATION", "COLLECTE", "STOCKAGE", "TRANSIT", "LIVRAISON"]
ColisPriorite = Literal["basse", "moyenne", "haute"]


class ColisCreate(BaseModel):
    description: str = Field(..., min_length=3, max_length=500)
    poids: int = Field(..., gt=0)
    client_id: int = Field(..., gt=0)
    destinataire_id: int = Field(..., gt=0)
    zone_id: int = Field(..., gt=0)
    priorite: ColisPriorite = "moyenne"


class ColisUpdate(BaseModel):
    description: str | None = Field(default=None, min_length=3, max_length=500)
    poids: int | None = Field(default=None, gt=0)
    client_id: int | None = Field(default=None, gt=0)
    destinataire_id: int | None = Field(default=None, gt=0)
    zone_id: int | None = Field(default=None, gt=0)
    priorite: ColisPriorite | None = None


class ColisStatusUpdate(BaseModel):
    statut: ColisStatut
    commentaire: str | None = Field(default=None, max_length=1000)


class ColisAssign(BaseModel):
    livreur_id: int = Field(..., gt=0)


class ColisResponse(BaseModel):
    id: int
    description: str
    numero_suivi: str
    poids: int
    statut: ColisStatut
    priorite: ColisPriorite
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