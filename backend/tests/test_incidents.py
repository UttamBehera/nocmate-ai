
import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


@pytest.fixture(autouse=True)
def disable_claude(monkeypatch):
    monkeypatch.setenv("NOCMATE_CLAUDE_ENABLED", "false")


def test_storage_incident_returns_safe_guidance():
    response = client.post(
        "/api/v1/incidents/diagnose",
        json={
            "title": "RAID degraded",
            "severity": "critical",
            "affected_system": "production-server-01",
            "symptoms": ["Storage disk alert"],
        },
    )

    assert response.status_code == 200
    result = response.json()
    assert result["assessment"].startswith("Initial hypotheses")
    assert result["automation_performed"] is False
    assert any(
        "RAID" in item or "storage" in item.lower()
        for item in result["possible_causes"]
    )


def test_unknown_incident_does_not_claim_root_cause():
    response = client.post(
        "/api/v1/incidents/diagnose",
        json={
            "title": "Unknown alert",
            "severity": "medium",
            "affected_system": "server-02",
            "symptoms": ["Unexpected service warning"],
        },
    )

    assert response.status_code == 200
    assert "unconfirmed" in response.json()["assessment"]


def test_invalid_severity_is_rejected():
    response = client.post(
        "/api/v1/incidents/diagnose",
        json={
            "title": "CPU alert",
            "severity": "urgent",
            "affected_system": "server-03",
            "symptoms": ["High CPU"],
        },
    )

    assert response.status_code == 422
