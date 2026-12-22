from app.modules.livreurs.models import Livreur
from app.modules.livreurs.schemas import (
    LivreurCreate,
    LivreurPage,
    LivreurResponse,
    LivreurUpdate,
)


def to_livreur_entity(livreur: LivreurCreate) -> Livreur:
    return Livreur(
        nom=livreur.nom,
        prenom=livreur.prenom,
        email=str(livreur.email).casefold(),
        telephone=livreur.telephone,
        vehicule=livreur.vehicule,
        zone_id=livreur.zone_id,
    )


def to_livreur_update_dict(livreur: LivreurUpdate) -> dict[str, object]:
    fields = livreur.model_dump(exclude_unset=True, exclude_none=True)
    if "email" in fields and isinstance(fields["email"], str):
        fields["email"] = fields["email"].casefold()
    return fields


def to_livreur_response(livreur: Livreur) -> LivreurResponse:
    return LivreurResponse.model_validate(livreur)


def to_livreur_page(
    items: list[Livreur], total: int, skip: int, limit: int
) -> LivreurPage:
    return LivreurPage(
        items=[to_livreur_response(livreur) for livreur in items],
        total=total,
        skip=skip,
        limit=limit,
    )
