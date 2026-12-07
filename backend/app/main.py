import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

from app.db.database import init_db
from app.db.incident_repository import (
    create_incident,
    get_incident,
    list_audit_events,
    list_incidents,
)
from app.services.claude_provider import diagnose_with_claude
from app.services.incident_diagnostics import diagnose_incident


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    """Initialize the database when the API starts."""
    init_db()
    yield


app = FastAPI(
    title="NOCMate AI API",
    description="AI-assisted data center operations platform",
    version="0.1.0",
    lifespan=lifespan,
)


class IncidentRequest(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    severity: Literal["low", "medium", "high", "critical"]
    affected_system: str = Field(min_length=1, max_length=200)
    symptoms: list[str] = Field(min_length=1, max_length=20)


@app.get("/health", tags=["Health"])
def health_check() -> dict[str, str]:
    """Return the application liveness status."""
    return {"status": "healthy"}


@app.get("/api/v1/system", tags=["System"])
def system_info() -> dict[str, str]:
    """Return basic application metadata."""
    return {
        "service": "nocmate-ai-api",
        "version": "0.1.0",
        "environment": "development",
    }


def _run_diagnosis(
    title: str,
    severity: str,
    affected_system: str,
    symptoms: list[str],
) -> dict:
    """Use Claude when enabled; otherwise use rule-based diagnosis."""
    enabled = os.getenv(
        "NOCMATE_CLAUDE_ENABLED", "false"
    ).strip().lower() == "true"

    if enabled:
        result = diagnose_with_claude(
            title=title,
            severity=severity,
            affected_system=affected_system,
            symptoms=symptoms,
        )
        if result is not None:
            return result

    return diagnose_incident(
        title=title,
        severity=severity,
        affected_system=affected_system,
        symptoms=symptoms,
    )


@app.post("/api/v1/incidents/diagnose", tags=["Incidents"])
def diagnose(request: IncidentRequest) -> dict:
    """Provide initial, rule-based incident troubleshooting guidance."""
    return _run_diagnosis(
        title=request.title,
        severity=request.severity,
        affected_system=request.affected_system,
        symptoms=request.symptoms,
    )


@app.post("/api/v1/incidents", tags=["Incidents"])
def create_incident_record(request: IncidentRequest) -> dict:
    """Diagnose and persist an incident with an audit event."""
    diagnosis = _run_diagnosis(
        title=request.title,
        severity=request.severity,
        affected_system=request.affected_system,
        symptoms=request.symptoms,
    )
    return create_incident(
        title=request.title,
        severity=request.severity,
        affected_system=request.affected_system,
        symptoms=request.symptoms,
        diagnosis=diagnosis,
    )


@app.get("/api/v1/incidents", tags=["Incidents"])
def get_incident_history(
    limit: int = Query(default=20, ge=1, le=100),
) -> list[dict]:
    """List recent incidents."""
    return list_incidents(limit=limit)


@app.get("/api/v1/incidents/{incident_id}", tags=["Incidents"])
def get_incident_record(incident_id: str) -> dict:
    """Retrieve a saved incident."""
    incident = get_incident(incident_id)
    if incident is None:
        raise HTTPException(status_code=404, detail="Incident not found")
    return incident


@app.get("/api/v1/incidents/{incident_id}/audit", tags=["Incidents"])
def get_incident_audit(incident_id: str) -> list[dict]:
    """Retrieve audit events for a saved incident."""
    if get_incident(incident_id) is None:
        raise HTTPException(status_code=404, detail="Incident not found")
    return list_audit_events(incident_id)
