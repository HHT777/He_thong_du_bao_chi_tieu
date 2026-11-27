"""Exercise migration and startup against real SQLite files and Uvicorn."""

import os
import re
import signal
import socket
import sqlite3
import subprocess
import sys
import tempfile
import time
from contextlib import closing
from pathlib import Path

import httpx
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool

from app.db.base import Base
from app.main import create_app


pytestmark = pytest.mark.e2e
ROOT = Path(__file__).resolve().parents[2]


def free_port() -> int:
    """Choose an available local port for direct Uvicorn startup."""
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def stop(process: subprocess.Popen, log_path: Path) -> None:
    """Terminate the server and its descendants on either platform."""
    if os.name == "nt" and log_path.exists():
        match = re.search(r"Started server process \[(\d+)\]", log_path.read_text(encoding="utf-8"))
        if match:
            try:
                os.kill(int(match.group(1)), signal.SIGTERM)
            except ProcessLookupError:
                pass
    if process.poll() is None:
        process.terminate()
    try:
        process.wait(timeout=5)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait(timeout=5)


def test_run_migrates_empty_db_preserves_user_and_triggers():
    """A fresh run permits registration; repeating it keeps data and append-only guards."""
    with tempfile.TemporaryDirectory(prefix="p5_run_", dir=ROOT) as directory:
        relative = Path(directory).relative_to(ROOT)
        database = Path(directory) / "budget.db"
        environment = os.environ.copy()
        environment["BUDGET_DATABASE_URL"] = f"sqlite:///./{(relative / 'budget.db').as_posix()}"
        environment["PYTHONIOENCODING"] = "utf-8"
        port = free_port()
        environment["BUDGET_PORT"] = str(port)
        flags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
        for attempt in (1, 2):
            log_path = Path(directory) / f"run_{attempt}.log"
            with log_path.open("w", encoding="utf-8") as log:
                process = subprocess.Popen(
                    [sys.executable, "scripts/tasks.py", "run"],
                    cwd=ROOT,
                    env=environment,
                    stdout=log,
                    stderr=subprocess.STDOUT,
                    creationflags=flags,
                )
                try:
                    with httpx.Client(base_url=f"http://127.0.0.1:{port}", timeout=5) as client:
                        for _ in range(100):
                            if process.poll() is not None:
                                pytest.fail(log_path.read_text(encoding="utf-8"))
                            try:
                                if client.get("/api/health").status_code == 200:
                                    assert process.poll() is None, log_path.read_text(
                                        encoding="utf-8"
                                    )
                                    break
                            except httpx.TransportError:
                                time.sleep(0.2)
                        else:
                            pytest.fail("Máy chủ không khởi động.")
                        if attempt == 1:
                            response = client.post(
                                "/api/auth/register",
                                json={
                                    "email": "fresh-run@example.test",
                                    "password": "Password1234!",
                                },
                            )
                            assert response.status_code == 201, response.text
                        else:
                            response = client.post(
                                "/api/auth/login",
                                json={
                                    "email": "fresh-run@example.test",
                                    "password": "Password1234!",
                                },
                            )
                            assert response.status_code == 200, response.text
                finally:
                    stop(process, log_path)
                if os.name == "nt":
                    time.sleep(2)
            assert "Đang cập nhật cấu trúc DB:" in log_path.read_text(encoding="utf-8")
        with closing(sqlite3.connect(database)) as connection:
            assert connection.execute("SELECT COUNT(*) FROM user").fetchone()[0] == 1
            triggers = {
                row[0]
                for row in connection.execute("SELECT name FROM sqlite_master WHERE type='trigger'")
            }
        assert triggers == {
            f"forbid_{table}_{action}"
            for table in ("budget_limit", "transaction_revision", "decision")
            for action in ("update", "delete")
        }


def test_direct_start_refuses_unmigrated_db_without_traceback():
    """Direct Uvicorn startup explains the required Alembic command and exits."""
    with tempfile.TemporaryDirectory(prefix="p5_direct_", dir=ROOT) as directory:
        relative = Path(directory).relative_to(ROOT)
        environment = os.environ.copy()
        environment["BUDGET_DATABASE_URL"] = f"sqlite:///./{(relative / 'empty.db').as_posix()}"
        environment["PYTHONIOENCODING"] = "utf-8"
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "uvicorn",
                "app.main:app",
                "--host",
                "127.0.0.1",
                "--port",
                str(free_port()),
            ],
            cwd=ROOT,
            env=environment,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=30,
            check=False,
        )
        assert result.returncode != 0
        assert "Hãy chạy: alembic upgrade head" in result.stderr
        assert "Traceback" not in result.stderr


def test_unexpected_database_error_has_safe_json():
    """An unplanned SQL failure keeps its details on the server only."""
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    api = create_app(engine=engine, jwt_secret="test-secret")
    with TestClient(api, raise_server_exceptions=False) as client:
        Base.metadata.drop_all(engine)
        response = client.post(
            "/api/auth/register",
            json={"email": "broken@example.test", "password": "Password1234!"},
        )
    assert response.status_code == 500
    assert response.json() == {
        "code": "database_error",
        "message": "Lỗi cơ sở dữ liệu. Vui lòng thử lại sau.",
    }
    assert "user" not in response.text
    engine.dispose()
