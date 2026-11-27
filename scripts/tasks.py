"""Run project tasks with the same commands on Windows and Unix."""

import argparse
import os
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
VENV = ROOT / ".venv"
VENV_PYTHON = VENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
SOURCE_PATHS = ("app", "src", "experiments", "scripts", "tests")


def run(*args: str, python: Path | None = None) -> int:
    """Execute a subprocess from the repository root and preserve its exit code."""
    command = [str(python or sys.executable), *args]
    try:
        return subprocess.run(command, cwd=ROOT, check=False).returncode
    except OSError as error:
        print(f"Không chạy được {command[0]}: {error}", file=sys.stderr)
        return 1


def project_python() -> Path:
    """Prefer the local virtual environment when it exists."""
    return VENV_PYTHON if VENV_PYTHON.is_file() else Path(sys.executable)


def setup() -> int:
    """Create a virtual environment, then install project and development dependencies."""
    if sys.version_info < (3, 11):
        print("Cần Python 3.11 trở lên để tạo môi trường.", file=sys.stderr)
        return 1
    if not VENV_PYTHON.is_file():
        status = run("-m", "venv", str(VENV), python=Path(sys.executable))
        if status:
            return status
    return run("-m", "pip", "install", "-e", ".[dev]", python=VENV_PYTHON)


def lint(python: Path) -> int:
    """Run both Ruff checks."""
    for args in (("check", *SOURCE_PATHS), ("format", "--check", *SOURCE_PATHS)):
        status = run("-m", "ruff", *args, python=python)
        if status:
            return status
    return 0


def test(python: Path) -> int:
    """Run fast pytest tests."""
    return run("-m", "pytest", "-m", "not slow and not e2e", python=python)


def check(python: Path) -> int:
    """Run lint, fast tests, BR/UC traceability, and legacy checksum checks."""
    for action in (
        lambda: lint(python),
        lambda: test(python),
        lambda: run("scripts/check_traceability.py", python=python),
        lambda: run("scripts/check_legacy_untouched.py", python=python),
    ):
        status = action()
        if status:
            return status
    return 0


def serve(python: Path) -> int:
    """Migrate the configured database before starting Uvicorn."""
    database_url = os.getenv("BUDGET_DATABASE_URL", "sqlite:///budget.db")
    database_name = (
        database_url.removeprefix("sqlite:///")
        if database_url.startswith("sqlite:///")
        else "DB từ BUDGET_DATABASE_URL"
    )
    print(f"Đang cập nhật cấu trúc DB: {database_name}", flush=True)
    status = run("-m", "alembic", "upgrade", "head", python=python)
    if status:
        return status
    return run(
        "-m",
        "uvicorn",
        "app.main:app",
        "--host",
        "127.0.0.1",
        "--port",
        os.getenv("BUDGET_PORT", "8000"),
        python=python,
    )


def unavailable(command: str) -> int:
    """Report a task reserved for a later project phase."""
    phase = {"e2e": "P6"}[command]
    print(f"{command}: chưa triển khai ở {phase}")
    return 2


def main() -> int:
    """Dispatch one command from the task interface."""
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Lệnh dự án quản lý ngân sách")
    parser.add_argument(
        "command",
        choices=("setup", "lint", "test", "check", "run", "exp-quick", "exp-all", "e2e"),
    )
    command = parser.parse_args().command
    if command == "setup":
        return setup()
    if command == "run":
        return serve(project_python())
    if command == "e2e":
        return unavailable(command)
    python = project_python()
    if command in {"exp-quick", "exp-all"}:
        for script in ("e1_ablation.py", "e2_scenarios.py", "e3_probabilistic.py"):
            status = run(str(ROOT / "experiments" / script), python=python)
            if status:
                return status
        status = run(
            str(ROOT / "experiments" / "e1_multiseed.py"),
            "--quick" if command == "exp-quick" else "--full",
            python=python,
        )
        if status:
            return status
        status = run(
            str(ROOT / "experiments" / "e4_robustness.py"),
            "--quick" if command == "exp-quick" else "--full",
            python=python,
        )
        if status:
            return status
        if command == "exp-all":
            return run(str(ROOT / "experiments" / "select_active.py"), python=python)
        return 0
    return {"lint": lint, "test": test, "check": check}[command](python)


if __name__ == "__main__":
    raise SystemExit(main())
