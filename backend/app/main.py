from typing import Literal

from fastapi import FastAPI
from pydantic import BaseModel, Field

from app.services.incident_diagnostics import diagnose_incident

app = FastAPI(
    title="NOCMate AI API",
    description="AI-assisted data center operations platform",
    version="0.1.0",
)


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




class IncidentRequest(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    severity: Literal["low", "medium", "high", "critical"]
    affected_system: str = Field(min_length=1, max_length=200)
    symptoms: list[str] = Field(min_length=1, max_length=20)


@app.post("/api/v1/incidents/diagnose", tags=["Incidents"])
def diagnose(request: IncidentRequest) -> dict:
    """Provide initial, rule-based incident troubleshooting guidance."""
    return diagnose_incident(
        title=request.title,
        severity=request.severity,
        affected_system=request.affected_system,
        symptoms=request.symptoms,
    )
