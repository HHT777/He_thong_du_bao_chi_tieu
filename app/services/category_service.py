"""Owner-filtered category lifecycle."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import Category
from app.errors import ApiError
from app.services.common import owned_category


def serialize_category(row: Category) -> dict[str, object]:
    """BR02, BR19: expose only nonsecret category fields."""
    return {"id": row.id, "name": row.name, "archived": row.archived}


def create_category(session: Session, user_id: int, name: str) -> dict[str, object]:
    """BR02, BR19: create a user-owned category."""
    cleaned = name.strip()
    if not cleaned:
        raise ApiError(422, "invalid_category", "Tên nhóm chi không được rỗng.")
    if session.scalar(
        select(Category.id).where(Category.user_id == user_id, Category.name == cleaned)
    ):
        raise ApiError(409, "category_exists", "Nhóm chi đã tồn tại.")
    row = Category(user_id=user_id, name=cleaned)
    session.add(row)
    session.commit()
    return serialize_category(row)


def list_categories(session: Session, user_id: int) -> list[dict[str, object]]:
    """BR02, BR19: list only the owner's categories."""
    rows = session.scalars(
        select(Category).where(Category.user_id == user_id).order_by(Category.id)
    ).all()
    return [serialize_category(row) for row in rows]


def rename_category(
    session: Session, user_id: int, category_id: int, name: str
) -> dict[str, object]:
    """BR02, BR19: rename an owned category."""
    row = owned_category(session, user_id, category_id)
    cleaned = name.strip()
    if not cleaned:
        raise ApiError(422, "invalid_category", "Tên nhóm chi không được rỗng.")
    row.name = cleaned
    session.commit()
    return serialize_category(row)


def archive_category(session: Session, user_id: int, category_id: int) -> dict[str, object]:
    """BR02, BR19: archive rather than delete a referenced category."""
    row = owned_category(session, user_id, category_id)
    row.archived = True
    session.commit()
    return serialize_category(row)
