
from app.db.incident_repository import (
    create_incident,
    get_incident,
    list_audit_events,
    list_incidents,
)


def sample_diagnosis():
    return {
        "assessment": "Initial hypotheses only; root cause is unconfirmed.",
        "possible_causes": ["Disk or storage-path failure"],
        "recommended_checks": ["Review storage-controller health."],
        "escalation": "Escalate immediately through the approved incident process.",
    }


def test_create_incident_persists_incident_and_audit(monkeypatch, tmp_path):
    monkeypatch.setenv("NOCMATE_DB_PATH", str(tmp_path / "test.db"))

    incident = create_incident(
        title="RAID degraded",
        severity="critical",
        affected_system="server-01",
        symptoms=["Storage disk alert"],
        diagnosis=sample_diagnosis(),
    )

    saved = get_incident(incident["id"])
    events = list_audit_events(incident["id"])

    assert saved is not None
    assert saved["title"] == "RAID degraded"
    assert saved["symptoms"] == ["Storage disk alert"]
    assert saved["automation_performed"] is False
    assert len(events) == 1
    assert events[0]["event_type"] == "diagnosis_created"
    assert events[0]["details"]["automation_performed"] is False


def test_missing_incident_returns_none(monkeypatch, tmp_path):
    monkeypatch.setenv("NOCMATE_DB_PATH", str(tmp_path / "test.db"))

    assert get_incident("does-not-exist") is None


def test_list_incidents_returns_saved_incident(monkeypatch, tmp_path):
    monkeypatch.setenv("NOCMATE_DB_PATH", str(tmp_path / "test.db"))

    created = create_incident(
        title="High CPU",
        severity="high",
        affected_system="server-02",
        symptoms=["CPU utilization above threshold"],
        diagnosis=sample_diagnosis(),
    )

    results = list_incidents()

    assert len(results) == 1
    assert results[0]["id"] == created["id"]
