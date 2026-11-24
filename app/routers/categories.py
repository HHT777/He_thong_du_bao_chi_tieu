"""Category HTTP adapter."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.deps import get_session, get_user_id
from app.schemas.api import CategoryInput
from app.services import category_service


router = APIRouter(prefix="/api/categories", tags=["categories"])


@router.post("", status_code=201)
def create(
    payload: CategoryInput,
    user_id: int = Depends(get_user_id),
    session: Session = Depends(get_session),
):
    """BR02, BR19: create a category."""
    return category_service.create_category(session, user_id, payload.name)


@router.get("")
def list_all(user_id: int = Depends(get_user_id), session: Session = Depends(get_session)):
    """BR02, BR19: list owned categories."""
    return category_service.list_categories(session, user_id)


@router.patch("/{category_id}")
def rename(
    category_id: int,
    payload: CategoryInput,
    user_id: int = Depends(get_user_id),
    session: Session = Depends(get_session),
):
    """BR02, BR19: rename an owned category."""
    return category_service.rename_category(session, user_id, category_id, payload.name)


@router.delete("/{category_id}")
def archive(
    category_id: int, user_id: int = Depends(get_user_id), session: Session = Depends(get_session)
):
    """BR02, BR19: archive rather than delete a category."""
    return category_service.archive_category(session, user_id, category_id)
