
import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    """Use an isolated SQLite database for each API test."""
    monkeypatch.setenv("NOCMATE_DB_PATH", str(tmp_path / "api-test.db"))

    with TestClient(app) as test_client:
        yield test_client


def incident_payload():
    return {
        "title": "RAID degraded alert",
        "severity": "high",
        "affected_system": "test-server-01",
        "symptoms": ["RAID degraded", "Disk health alert"],
    }


def test_create_incident_and_retrieve_it(client):
    created_response = client.post(
        "/api/v1/incidents",
        json=incident_payload(),
    )

    assert created_response.status_code == 200
    created = created_response.json()
    incident_id = created["id"]

    assert created["title"] == "RAID degraded alert"
    assert created["automation_performed"] is False

    detail_response = client.get(f"/api/v1/incidents/{incident_id}")

    assert detail_response.status_code == 200
    assert detail_response.json()["id"] == incident_id


def test_created_incident_appears_in_history(client):
    created_response = client.post(
        "/api/v1/incidents",
        json=incident_payload(),
    )
    assert created_response.status_code == 200
    incident_id = created_response.json()["id"]

    history_response = client.get("/api/v1/incidents")

    assert history_response.status_code == 200
    assert any(
        incident["id"] == incident_id
        for incident in history_response.json()
    )


def test_created_incident_has_audit_event(client):
    created_response = client.post(
        "/api/v1/incidents",
        json=incident_payload(),
    )
    assert created_response.status_code == 200
    incident_id = created_response.json()["id"]

    audit_response = client.get(
        f"/api/v1/incidents/{incident_id}/audit"
    )

    assert audit_response.status_code == 200
    events = audit_response.json()
    assert len(events) == 1
    assert events[0]["event_type"] == "diagnosis_created"


def test_missing_incident_returns_404(client):
    response = client.get("/api/v1/incidents/does-not-exist")

    assert response.status_code == 404
    assert response.json()["detail"] == "Incident not found"


def test_missing_incident_audit_returns_404(client):
    response = client.get(
        "/api/v1/incidents/does-not-exist/audit"
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Incident not found"
