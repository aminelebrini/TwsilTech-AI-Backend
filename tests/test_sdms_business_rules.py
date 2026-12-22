import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.core.database import Base, get_db
from app.main import app
from app.modules.auth.models import User
from app.modules.auth.security import create_access_token, hash_password
from app.modules.zones.models import Zone


@pytest.fixture
def test_context():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)

    def override_get_db():
        with Session(engine) as db:
            yield db

    app.dependency_overrides[get_db] = override_get_db
    with Session(engine) as db:
        zone_casa = Zone(nom="Casablanca Centre", code_postal="20000")
        zone_rabat = Zone(nom="Rabat Agdal", code_postal="10000")
        admin = User(
            nom="Admin SDMS",
            email="admin@tawsiltech.ma",
            password_hash=hash_password("admin-password"),
            role="admin",
            is_active=True,
        )
        db.add_all([zone_casa, zone_rabat, admin])
        db.commit()
        db.refresh(admin)
        admin_token = create_access_token(admin)
        casa_id = zone_casa.id
        rabat_id = zone_rabat.id

    with TestClient(app) as client:
        yield {
            "client": client,
            "admin_headers": {"Authorization": f"Bearer {admin_token}"},
            "casa_id": casa_id,
            "rabat_id": rabat_id,
        }

    app.dependency_overrides.clear()
    Base.metadata.drop_all(engine)
    engine.dispose()


def _signup_and_login(client: TestClient, payload: dict[str, object]) -> tuple[dict, dict]:
    signup = client.post("/auth/signup", json=payload)
    assert signup.status_code == 201, signup.text
    login = client.post(
        "/auth/login",
        json={"email": payload["email"], "password": payload["password"]},
    )
    assert login.status_code == 200, login.text
    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
    return signup.json(), headers


def test_colis_lifecycle_business_rules_and_public_tracking(test_context):
    client: TestClient = test_context["client"]
    admin_headers = test_context["admin_headers"]
    casa_id = test_context["casa_id"]
    rabat_id = test_context["rabat_id"]

    client_user, client_headers = _signup_and_login(
        client,
        {
            "nom": "Bennani",
            "prenom": "Sara",
            "email": "sara.client@example.com",
            "password": "secure-password",
            "role": "client",
            "telephone": "0611111111",
            "adresse": "Rue 1, Casablanca",
        },
    )
    livreur_casa, livreur_casa_headers = _signup_and_login(
        client,
        {
            "nom": "Alami",
            "prenom": "Youssef",
            "email": "youssef.livreur@example.com",
            "password": "secure-password",
            "role": "livreur",
            "telephone": "0622222222",
            "vehicule": "Moto",
            "zone_id": casa_id,
        },
    )
    livreur_rabat, _ = _signup_and_login(
        client,
        {
            "nom": "Idrissi",
            "prenom": "Karim",
            "email": "karim.livreur@example.com",
            "password": "secure-password",
            "role": "livreur",
            "telephone": "0633333333",
            "vehicule": "Camionnette",
            "zone_id": rabat_id,
        },
    )

    dest = client.post(
        "/destinataires/",
        headers=client_headers,
        json={
            "nom": "Tazi",
            "prenom": "Nadia",
            "email": "nadia.dest@example.com",
            "telephone": "0644444444",
            "adresse": "Boulevard Zerktouni, Casablanca",
        },
    )
    assert dest.status_code == 201, dest.text
    dest_id = dest.json()["id"]

    # Rule 1: Creating a Colis sets statut='cree' and creates initial HistoriqueLivraison
    created_colis = client.post(
        "/colis/",
        headers=client_headers,
        json={
            "description": "Ordinateur portable",
            "poids": 2.5,
            "ville_destination": "Casablanca",
            "destinataire_id": dest_id,
            "zone_id": casa_id,
            "priorite": "haute",
        },
    )
    assert created_colis.status_code == 201, created_colis.text
    colis_data = created_colis.json()
    colis_id = colis_data["id"]
    numero_suivi = colis_data["numero_suivi"]
    assert colis_data["statut"] == "cree"
    assert colis_data["priorite"] == "haute"
    assert colis_data["ville_destination"] == "Casablanca"
    assert colis_data["client_id"] == client_user["client_id"]

    # Public tracking (no auth headers) must succeed with initial history
    public_tracking = client.get(f"/colis/suivi/{numero_suivi}")
    assert public_tracking.status_code == 200
    assert public_tracking.json()["colis"]["numero_suivi"] == numero_suivi
    assert len(public_tracking.json()["historique"]) == 1
    assert public_tracking.json()["historique"][0]["statut"] == "cree"

    public_history = client.get(f"/colis/suivi/{numero_suivi}/historique")
    assert public_history.status_code == 200
    assert len(public_history.json()) == 1

    # Rule 3: Assigning a Colis to a Livreur in a different zone raises 400
    wrong_zone_assign = client.patch(
        f"/colis/{colis_id}/affectation",
        headers=admin_headers,
        json={"livreur_id": livreur_rabat["livreur_id"]},
    )
    assert wrong_zone_assign.status_code == 400

    # Assigning a Colis to a Livreur in the same zone succeeds
    valid_assign = client.patch(
        f"/colis/{colis_id}/affectation",
        headers=admin_headers,
        json={"livreur_id": livreur_casa["livreur_id"]},
    )
    assert valid_assign.status_code == 200
    assert valid_assign.json()["livreur_id"] == livreur_casa["livreur_id"]

    # Rule 1: Status update creates a new HistoriqueLivraison entry
    collecte = client.patch(
        f"/colis/{colis_id}/statut",
        headers=livreur_casa_headers,
        json={"statut": "en_transit", "commentaire": "En cours de livraison"},
    )
    assert collecte.status_code == 200
    assert collecte.json()["statut"] == "en_transit"

    # Rule 2: Setting statut='livre' without non-empty preuve_livraison raises 400
    missing_proof = client.patch(
        f"/colis/{colis_id}/statut",
        headers=livreur_casa_headers,
        json={"statut": "livre", "commentaire": "Livré"},
    )
    assert missing_proof.status_code == 400

    blank_proof = client.patch(
        f"/colis/{colis_id}/statut",
        headers=livreur_casa_headers,
        json={"statut": "livre", "preuve_livraison": "   "},
    )
    assert blank_proof.status_code == 400

    # Valid delivery with preuve_livraison succeeds
    delivered = client.patch(
        f"/colis/{colis_id}/statut",
        headers=livreur_casa_headers,
        json={
            "statut": "livre",
            "commentaire": "Remis en main propre",
            "preuve_livraison": "uploads/preuves/sign_123.png",
        },
    )
    assert delivered.status_code == 200
    assert delivered.json()["statut"] == "livre"
    assert delivered.json()["preuve_livraison"] == "uploads/preuves/sign_123.png"

    final_tracking = client.get(f"/colis/suivi/{numero_suivi}")
    assert final_tracking.status_code == 200
    assert [entry["statut"] for entry in final_tracking.json()["historique"]] == [
        "cree",
        "en_transit",
        "livre",
    ]


def test_rbac_protection_and_listing_filters_sorting_pagination(test_context):
    client: TestClient = test_context["client"]
    admin_headers = test_context["admin_headers"]
    casa_id = test_context["casa_id"]
    rabat_id = test_context["rabat_id"]

    # Protected routes reject unauthenticated access
    assert client.get("/colis/").status_code == 401
    assert client.get("/clients/").status_code == 401
    assert client.get("/zones/").status_code == 401
    assert client.get("/historique/").status_code == 401

    client_user, client_headers = _signup_and_login(
        client,
        {
            "nom": "ClientOne",
            "prenom": "Ali",
            "email": "ali.client@example.com",
            "password": "secure-password",
            "role": "client",
            "telephone": "0655555555",
            "adresse": "Adresse A",
        },
    )

    # Non-admin cannot access admin-only routes
    assert client.get("/clients/", headers=client_headers).status_code == 403
    assert client.get("/historique/", headers=client_headers).status_code == 403
    assert (
        client.post(
            "/zones/",
            headers=client_headers,
            json={"name": "Tanger", "code_postal": "90000"},
        ).status_code
        == 403
    )

    dest = client.post(
        "/destinataires/",
        headers=admin_headers,
        json={
            "nom": "Dest",
            "prenom": "Omar",
            "email": "omar.dest@example.com",
            "telephone": "0666666666",
            "adresse": "Adresse B",
        },
    )
    dest_id = dest.json()["id"]

    for desc, ville, zone_id, priorite, poids in [
        ("Alpha Box", "Casablanca", casa_id, "haute", 5.0),
        ("Beta Envelope", "Rabat", rabat_id, "basse", 1.0),
        ("Gamma Crate", "Casablanca", casa_id, "normale", 10.0),
    ]:
        res = client.post(
            "/colis/",
            headers=admin_headers,
            json={
                "description": desc,
                "poids": poids,
                "ville_destination": ville,
                "client_id": client_user["client_id"],
                "destinataire_id": dest_id,
                "zone_id": zone_id,
                "priorite": priorite,
            },
        )
        assert res.status_code == 201, res.text

    # Filter by ville + priorite + sorting + pagination
    filtered = client.get(
        "/colis/",
        headers=admin_headers,
        params={
            "ville": "Casablanca",
            "statut": "cree",
            "sort_by": "poids",
            "sort_order": "asc",
            "skip": 0,
            "limit": 1,
        },
    )
    assert filtered.status_code == 200
    body = filtered.json()
    assert body["total"] == 2
    assert len(body["items"]) == 1
    assert body["items"][0]["description"] == "Alpha Box"

    # Search by keyword & zone name
    searched = client.get(
        "/colis/",
        headers=admin_headers,
        params={"search": "Beta", "zone": "Rabat"},
    )
    assert searched.status_code == 200
    assert searched.json()["total"] == 1
    assert searched.json()["items"][0]["ville_destination"] == "Rabat"

    # Paginated zones with search and sort
    zones_page = client.get(
        "/zones/",
        headers=client_headers,
        params={"search": "Rabat", "sort_by": "nom", "sort_order": "asc"},
    )
    assert zones_page.status_code == 200
    assert zones_page.json()["total"] == 1
    assert zones_page.json()["items"][0]["name"] == "Rabat Agdal"


def test_cors_allows_vite_origins(test_context):
    client: TestClient = test_context["client"]
    for origin in ("http://localhost:5173", "http://127.0.0.1:5173"):
        response = client.options(
            "/auth/login",
            headers={
                "Origin": origin,
                "Access-Control-Request-Method": "POST",
            },
        )
        assert response.status_code == 200
        assert response.headers.get("access-control-allow-origin") == origin
