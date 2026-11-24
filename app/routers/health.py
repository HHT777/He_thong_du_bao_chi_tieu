"""Health HTTP adapter."""

from fastapi import APIRouter


router = APIRouter(prefix="/api", tags=["health"])


@router.get("/health")
def health():
    """Return a simple process health signal."""
    return {"status": "ok"}
