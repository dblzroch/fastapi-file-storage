"""File storage application entrypoint."""

from fastapi import FastAPI

from filestore.api import api_router

app = FastAPI(
    title="File Storage API",
    description=(
        "File upload service with presigned URLs, thumbnails, and per-user quotas"
    ),
    version="0.1.0",
)

app.include_router(api_router, prefix="/api/v1")


@app.get("/health")
async def health() -> dict[str, str]:
    """Health check endpoint."""
    return {"status": "ok"}
