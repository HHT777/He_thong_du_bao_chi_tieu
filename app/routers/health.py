"""Health HTTP adapter."""

from fastapi import APIRouter, Request


router = APIRouter(prefix="/api", tags=["health"])


@router.get("/health")
def health(request: Request):
    """Return a simple process health signal."""
    return {"status": "ok", "demo_mode": request.app.state.demo_mode}
