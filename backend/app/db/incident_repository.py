
import json
import uuid
from datetime import UTC, datetime
from typing import Any

from app.db.database import get_connection, init_db


def _now() -> str:
    return datetime.now(UTC).isoformat()


def create_incident(
    *,
    title: str,
    severity: str,
    affected_system: str,
    symptoms: list[str],
    diagnosis: dict[str, Any],
) -> dict[str, Any]:
    """Persist a diagnostic result and its audit event."""
    init_db()
    incident_id = str(uuid.uuid4())
    created_at = _now()

    incident = {
        "id": incident_id,
        "title": title,
        "severity": severity,
        "affected_system": affected_system,
        "symptoms": symptoms,
        "assessment": diagnosis["assessment"],
        "possible_causes": diagnosis["possible_causes"],
        "recommended_checks": diagnosis["recommended_checks"],
        "escalation": diagnosis["escalation"],
        "automation_performed": False,
        "created_at": created_at,
    }

    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO incidents (
                id, title, severity, affected_system, symptoms_json,
                assessment, possible_causes_json, recommended_checks_json,
                escalation, automation_performed, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                incident["id"],
                incident["title"],
                incident["severity"],
                incident["affected_system"],
                json.dumps(incident["symptoms"]),
                incident["assessment"],
                json.dumps(incident["possible_causes"]),
                json.dumps(incident["recommended_checks"]),
                incident["escalation"],
                0,
                incident["created_at"],
            ),
        )
        connection.execute(
            """
            INSERT INTO audit_events (
                incident_id, event_type, details_json, created_at
            ) VALUES (?, ?, ?, ?)
            """,
            (
                incident_id,
                "diagnosis_created",
                json.dumps(
                    {
                        "severity": severity,
                        "automation_performed": False,
                    }
                ),
                created_at,
            ),
        )

    return incident


def get_incident(incident_id: str) -> dict[str, Any] | None:
    """Retrieve one incident by its ID."""
    init_db()

    with get_connection() as connection:
        row = connection.execute(
            "SELECT * FROM incidents WHERE id = ?",
            (incident_id,),
        ).fetchone()

    if row is None:
        return None

    return {
        "id": row["id"],
        "title": row["title"],
        "severity": row["severity"],
        "affected_system": row["affected_system"],
        "symptoms": json.loads(row["symptoms_json"]),
        "assessment": row["assessment"],
        "possible_causes": json.loads(row["possible_causes_json"]),
        "recommended_checks": json.loads(row["recommended_checks_json"]),
        "escalation": row["escalation"],
        "automation_performed": bool(row["automation_performed"]),
        "created_at": row["created_at"],
    }


def list_incidents(limit: int = 20) -> list[dict[str, Any]]:
    """List the most recent incidents, with a bounded result count."""
    init_db()
    safe_limit = max(1, min(limit, 100))

    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT id FROM incidents
            ORDER BY created_at DESC, id DESC
            LIMIT ?
            """,
            (safe_limit,),
        ).fetchall()

    incidents = []
    for row in rows:
        incident = get_incident(row["id"])
        if incident is not None:
            incidents.append(incident)

    return incidents


def list_audit_events(incident_id: str) -> list[dict[str, Any]]:
    """Retrieve audit events for an incident in insertion order."""
    init_db()

    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT id, incident_id, event_type, details_json, created_at
            FROM audit_events
            WHERE incident_id = ?
            ORDER BY id ASC
            """,
            (incident_id,),
        ).fetchall()

    return [
        {
            "id": row["id"],
            "incident_id": row["incident_id"],
            "event_type": row["event_type"],
            "details": json.loads(row["details_json"]),
            "created_at": row["created_at"],
        }
        for row in rows
    ]
