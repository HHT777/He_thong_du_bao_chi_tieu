"""Read-only Alembic revision check for production app startup."""

from pathlib import Path

from alembic.config import Config
from alembic.runtime.migration import MigrationContext
from alembic.script import ScriptDirectory
from sqlalchemy import Engine, inspect
from sqlalchemy.exc import SQLAlchemyError


ALEMBIC_CONFIG = Path(__file__).resolve().parents[2] / "alembic.ini"
SCHEMA_MESSAGE = "Cơ sở dữ liệu chưa ở phiên bản cấu trúc mới nhất. Hãy chạy: alembic upgrade head"


def schema_is_current(engine: Engine) -> bool:
    """Require the database revision and core table to match Alembic head."""
    config = Config(str(ALEMBIC_CONFIG))
    config.set_main_option("script_location", str(ALEMBIC_CONFIG.parent / "migrations"))
    heads = ScriptDirectory.from_config(config).get_heads()
    if len(heads) != 1:
        return False
    try:
        with engine.connect() as connection:
            revision = MigrationContext.configure(connection).get_current_revision()
            return revision == heads[0] and inspect(connection).has_table("user")
    except SQLAlchemyError:
        return False
