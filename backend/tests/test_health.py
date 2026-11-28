from fastapi.testclient import TestClient

from app.main import app
from app.core.database import get_db


class FakeResult:
    def scalar(self):
        return 1


class FakeSession:
    def execute(self, statement):
        return FakeResult()


def override_get_db():
    yield FakeSession()


app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)


def test_root_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["status"] == "running"


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_database_health_endpoint():
    response = client.get("/api/v1/health/database")

    assert response.status_code == 200
    assert response.json()["database"] == "connected"
    assert response.json()["test_query"] == 1
