import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.core.database import Base, get_db
from app.main import app
from app.modules.zones.models import Zone


@pytest.fixture
def client():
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
        db.add(Zone(nom="Test zone", code_postal="10000"))
        db.commit()
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    Base.metadata.drop_all(engine)
    engine.dispose()


def test_client_signup_login_and_current_user(client):
    signup = client.post(
        "/auth/signup",
        json={
            "nom": "Client",
            "prenom": "Test",
            "email": "client@example.com",
            "password": "secure-password",
            "role": "client",
            "telephone": "0612345678",
            "adresse": "Test address",
        },
    )

    assert signup.status_code == 201
    assert signup.json()["client_id"] is not None
    assert "password_hash" not in signup.json()

    login = client.post(
        "/auth/login",
        json={"email": "client@example.com", "password": "secure-password"},
    )

    assert login.status_code == 200
    assert login.json()["token_type"] == "bearer"
    assert login.json()["user"]["role"] == "client"
    assert login.json()["user"]["client_id"] == signup.json()["client_id"]

    current_user = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {login.json()['access_token']}"},
    )
    assert current_user.status_code == 200
    assert current_user.json()["id"] == signup.json()["id"]


def test_livreur_signup_creates_linked_profile(client):
    response = client.post(
        "/auth/signup",
        json={
            "nom": "Livreur",
            "prenom": "Test",
            "email": "livreur@example.com",
            "password": "secure-password",
            "role": "livreur",
            "telephone": "0612345679",
            "vehicule": "Moto",
            "zone_id": 1,
        },
    )

    assert response.status_code == 201
    assert response.json()["livreur_id"] is not None
    assert response.json()["client_id"] is None


def test_signup_rejects_admin_and_missing_profile_fields(client):
    admin = client.post(
        "/auth/signup",
        json={
            "nom": "Admin",
            "email": "admin@example.com",
            "password": "secure-password",
            "role": "admin",
        },
    )
    missing_profile = client.post(
        "/auth/signup",
        json={
            "nom": "Client",
            "email": "incomplete@example.com",
            "password": "secure-password",
            "role": "client",
        },
    )

    assert admin.status_code == 422
    assert missing_profile.status_code == 422


def test_me_requires_valid_token(client):
    response = client.get("/auth/me")

    assert response.status_code == 401
