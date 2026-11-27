"""Extract committed HEAD into a temporary directory and verify setup, run, registration."""

import os
import secrets
import socket
import subprocess
import sys
import tarfile
import tempfile
import time
from pathlib import Path

import httpx


ROOT = Path(__file__).resolve().parents[1]


def free_port() -> int:
    """Choose a loopback port for an isolated fresh app."""
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def main() -> int:
    """Verify installation, Alembic startup, and registration on a clean snapshot."""
    with tempfile.TemporaryDirectory(prefix="ngansach_clean_") as temporary:
        checkout = Path(temporary) / "checkout"
        checkout.mkdir()
        archive = Path(temporary) / "source.tar"
        subprocess.run(
            ["git", "archive", "--format=tar", "HEAD", "-o", str(archive)],
            cwd=ROOT,
            check=True,
        )
        with tarfile.open(archive, "r:") as source:
            for member in source.getmembers():
                target = (checkout / member.name).resolve()
                if not target.is_relative_to(checkout.resolve()):
                    raise ValueError("Unsafe path in committed archive")
            source.extractall(checkout)
        setup = subprocess.run(
            [sys.executable, "scripts/tasks.py", "setup"], cwd=checkout, check=False
        )
        if setup.returncode:
            return setup.returncode
        port = free_port()
        environment = os.environ.copy()
        environment.update(
            {
                "BUDGET_PORT": str(port),
                "BUDGET_DATABASE_URL": "sqlite:///budget.db",
                "JWT_SECRET": secrets.token_urlsafe(32),
                "DEMO_MODE": "false",
                "PYTHONIOENCODING": "utf-8",
            }
        )
        command = [sys.executable, "scripts/tasks.py", "run"]
        with (checkout / "run.log").open("w", encoding="utf-8") as log:
            process = subprocess.Popen(
                command,
                cwd=checkout,
                env=environment,
                stdout=log,
                stderr=subprocess.STDOUT,
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
            )
            try:
                with httpx.Client(base_url=f"http://127.0.0.1:{port}", timeout=5) as client:
                    for _ in range(100):
                        if process.poll() is not None:
                            raise RuntimeError("run dừng trước khi sẵn sàng")
                        try:
                            if client.get("/api/health").status_code == 200:
                                break
                        except httpx.TransportError:
                            time.sleep(0.2)
                    else:
                        raise RuntimeError("run không sẵn sàng")
                    response = client.post(
                        "/api/auth/register",
                        json={"email": "clean@example.test", "password": "clean-password-123"},
                    )
                    assert response.status_code == 201, response.text
                    print("Clean clone: setup, migrate/run, register 201.")
            finally:
                if os.name == "nt":
                    subprocess.run(
                        ["taskkill", "/T", "/F", "/PID", str(process.pid)],
                        capture_output=True,
                        check=False,
                    )
                else:
                    process.terminate()
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait(timeout=5)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
