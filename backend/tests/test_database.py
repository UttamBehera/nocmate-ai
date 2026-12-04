
import sqlite3

import pytest

from app.db.database import get_connection, init_db


def test_init_db_creates_tables(monkeypatch, tmp_path):
    db_path = tmp_path / "test_nocmate.db"
    monkeypatch.setenv("NOCMATE_DB_PATH", str(db_path))

    init_db()

    with get_connection() as connection:
        tables = {
            row["name"]
            for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type = ?",
                ("table",),
            )
        }

    assert "incidents" in tables
    assert "audit_events" in tables


def test_database_enforces_foreign_key(monkeypatch, tmp_path):
    db_path = tmp_path / "test_nocmate.db"
    monkeypatch.setenv("NOCMATE_DB_PATH", str(db_path))
    init_db()

    with pytest.raises(sqlite3.IntegrityError), get_connection() as connection:
        connection.execute(
            """
                INSERT INTO audit_events
                    (incident_id, event_type, details_json, created_at)
                VALUES (?, ?, ?, ?)
                """,
            ("missing-incident", "diagnosis_created", "{}", "2026-12-04T00:00:00Z"),
        )
