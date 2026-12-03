from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_endpoint() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_system_endpoint() -> None:
    response = client.get("/api/v1/system")

    assert response.status_code == 200
    assert response.json()["service"] == "nocmate-ai-api"


def test_openapi_documentation_available() -> None:
    response = client.get("/openapi.json")

    assert response.status_code == 200
