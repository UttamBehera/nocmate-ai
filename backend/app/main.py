from fastapi import FastAPI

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
