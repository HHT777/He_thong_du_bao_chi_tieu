"""Generate report ERD and dictionary after validating the Alembic SQLite schema."""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from pathlib import Path

from sqlalchemy import create_engine, inspect, text
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.db.base import Base  # noqa: E402
from app.db import models  # noqa: E402, F401 - registers mapped tables

TABLES = set(Base.metadata.tables)
APPEND_ONLY = ("budget_limit", "transaction_revision", "decision")
EXPECTED_TRIGGERS = {
    f"forbid_{table}_{action}" for table in APPEND_ONLY for action in ("update", "delete")
}


def main() -> int:
    """Migrate a temporary database and produce schema-derived documentation."""
    if len(TABLES) != 10:
        raise AssertionError(f"Expected 10 business tables; got {len(TABLES)}")
    with tempfile.TemporaryDirectory(prefix="p7_schema_") as temporary:
        database = Path(temporary) / "schema.sqlite"
        env = os.environ.copy()
        env["BUDGET_DATABASE_URL"] = f"sqlite:///{database.as_posix()}"
        result = subprocess.run(
            [sys.executable, "-m", "alembic", "-c", "alembic.ini", "upgrade", "head"],
            cwd=ROOT,
            env=env,
            check=False,
        )
        if result.returncode:
            return result.returncode
        engine = create_engine(f"sqlite:///{database.as_posix()}")
        inspector = inspect(engine)
        actual_tables = set(inspector.get_table_names()) - {"alembic_version"}
        actual_tables = {name for name in actual_tables if not name.startswith("sqlite_")}
        assert actual_tables == TABLES, (sorted(actual_tables), sorted(TABLES))
        actual_columns = {
            table: [column["name"] for column in inspector.get_columns(table)]
            for table in actual_tables
        }
        metadata_columns = {
            table: [column.name for column in Base.metadata.tables[table].columns]
            for table in TABLES
        }
        assert {table: sorted(cols) for table, cols in actual_columns.items()} == {
            table: sorted(cols) for table, cols in metadata_columns.items()
        }
        with engine.connect() as connection:
            actual_triggers = set(
                connection.execute(
                    text("SELECT name FROM sqlite_master WHERE type='trigger'")
                ).scalars()
            )
        engine.dispose()
        assert actual_triggers == EXPECTED_TRIGGERS, (
            sorted(actual_triggers),
            sorted(EXPECTED_TRIGGERS),
        )
    output = ROOT / "docs" / "report" / "generated"
    output.mkdir(parents=True, exist_ok=True)
    dictionary, erd, missing = render_dictionary()
    (output / "data_dictionary.md").write_text(dictionary, encoding="utf-8")
    (output / "erd.puml").write_text(erd, encoding="utf-8")
    columns_count = sum(len(columns) for columns in metadata_columns.values())
    print(
        f"SCHEMA_MATCH tables=10 columns={columns_count} triggers=6 missing_descriptions={missing}"
    )
    return 0


def render_dictionary() -> tuple[str, str, int]:
    """Render dictionary and PlantUML ERD from mapped SQLAlchemy metadata."""
    lines = [
        "# Từ điển dữ liệu (SQLAlchemy metadata)",
        "",
        "Đối chiếu bằng SQLite tạm sau `alembic upgrade head`.",
        "",
    ]
    puml = [
        "@startuml",
        "!pragma layout smetana",
        "hide circle",
        "skinparam dpi 200",
        "skinparam defaultFontName Arial",
        "skinparam shadowing false",
        "skinparam maxMessageSize 220",
        "skinparam linetype ortho",
    ]
    missing = 0
    tables = {table.name: table for table in Base.metadata.sorted_tables}
    descriptions = yaml.safe_load(
        (ROOT / "docs" / "report" / "column_descriptions.yaml").read_text(encoding="utf-8")
    )
    expected_descriptions = {
        table_name: {column.name for column in table.columns}
        for table_name, table in tables.items()
    }
    assert set(descriptions) == set(expected_descriptions)
    assert {table: set(columns) for table, columns in descriptions.items()} == expected_descriptions
    for table_name, table in tables.items():
        lines.extend(
            [
                f"## `{table_name}`",
                "",
                "| Tên | Kiểu | Ràng buộc | Mặc định | NULL | Diễn giải |",
                "|---|---|---|---|---|---|",
            ]
        )
        puml.append(f'entity "{table_name}" as {table_name} {{')
        for column in table.columns:
            constraints = []
            if column.primary_key:
                constraints.append("PK")
            if column.unique:
                constraints.append("UNIQUE")
            if column.index:
                constraints.append("INDEX")
            constraints.extend(f"FK → {fk.target_fullname}" for fk in column.foreign_keys)
            constraints.extend(
                f"CHECK {check.name or check.sqltext}"
                for check in table.constraints
                if check.__class__.__name__ == "CheckConstraint"
                and column.name in str(check.sqltext)
            )
            default = (
                column.default.arg
                if column.default is not None
                else (column.server_default.arg if column.server_default is not None else "—")
            )
            if callable(default):
                default = f"{default.__name__}()"
            entry = descriptions[table_name][column.name]
            description = entry["description"]
            if description == "cần xác nhận":
                missing += 1
            lines.append(
                f"| `{column.name}` | `{column.type}` | {', '.join(constraints) or '—'} "
                f"| `{default}` | {'Có' if column.nullable else 'Không'} | {description} <br>Nguồn: `{entry['source']}` |"
            )
            puml.append(f"  {'*' if column.primary_key else ''}{column.name} : {column.type}")
        lines.append("")
        puml.append("}")
    lines.extend(
        ["## Trigger chỉ-thêm-dòng", "", "| Tên | Bảng | Thao tác bị chặn |", "|---|---|---|"]
    )
    for trigger in sorted(EXPECTED_TRIGGERS):
        table, action = trigger.removeprefix("forbid_").rsplit("_", 1)
        lines.append(f"| `{trigger}` | `{table}` | {action.upper()} |")
    for table in tables.values():
        for foreign_key in table.foreign_keys:
            puml.append(f"{table.name} }}o--|| {foreign_key.target_fullname.split('.')[0]}")
    puml.append("@enduml")
    return "\n".join(lines) + "\n", "\n".join(puml) + "\n", missing


if __name__ == "__main__":
    raise SystemExit(main())
