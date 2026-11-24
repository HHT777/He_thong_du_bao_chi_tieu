"""Read-only research artifact HTTP adapter."""

from fastapi import APIRouter

from app.services import lab_service


router = APIRouter(prefix="/api/lab", tags=["lab"])


@router.get("/results")
def results():
    """Return curated result metadata from JSON artifacts."""
    return lab_service.lab_results()


@router.get("/model")
def model():
    """Return active model metadata without raw residual arrays."""
    return lab_service.lab_model()
