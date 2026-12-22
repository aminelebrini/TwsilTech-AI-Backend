import unittest

from fastapi.testclient import TestClient

from app.main import app
from app.modules.auth.models import User
from app.modules.auth.security import get_current_user
from app.modules.zones.router import get_zone_service
from app.modules.zones.service import ZoneService


class FakeZoneRepository:
    def __init__(self):
        self.called_create_method = False

    def create(self, zone):
        self.called_create_method = True
        zone.id = 1
        return zone


class TestZoneFlow(unittest.TestCase):
    def setUp(self):
        self.fake_repo_zone = FakeZoneRepository()
        self.zone_service = ZoneService(zone_repository=self.fake_repo_zone)

        app.dependency_overrides[get_zone_service] = lambda: self.zone_service
        app.dependency_overrides[get_current_user] = lambda: User(
            id=1,
            nom="Admin",
            email="admin@tawsiltech.ma",
            password_hash="hashed",
            role="admin",
            is_active=True,
        )
        self.client = TestClient(app)

    def test_create_zone(self):
        response = self.client.post(
            "/zones/", json={"name": "Test Zone", "code_postal": "46000"}
        )

        self.assertEqual(response.status_code, 201)
        self.assertTrue(self.fake_repo_zone.called_create_method)

    def tearDown(self):
        app.dependency_overrides.clear()
