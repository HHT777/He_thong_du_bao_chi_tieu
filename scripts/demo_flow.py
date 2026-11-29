"""Run the complete P4 demo against a migrated SQLite file and real Uvicorn."""

import json
import os
import re
import secrets
import shutil
import socket
import sqlite3
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import httpx


ROOT = Path(__file__).resolve().parents[1]
DEMO_DATE = "2026-11-01"
MARKS = (10, 15, 20, 25)


def free_port() -> int:
    """Reserve an ephemeral loopback port briefly for the child server."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def checked(response: httpx.Response, status: int, label: str) -> dict | list:
    """Fail loudly on the first wrong HTTP contract and print each verified step."""
    if response.status_code != status:
        raise RuntimeError(f"{label}: HTTP {response.status_code}, cần {status}: {response.text}")
    payload = response.json()
    print(f"OK {label}: HTTP {status}", flush=True)
    return payload


def verify_lab(client: httpx.Client) -> None:
    """Expose only curated artifact metadata, never local paths or OS names."""
    results = checked(client.get("/api/lab/results"), 200, "lab/results")
    model = checked(client.get("/api/lab/model"), 200, "lab/model")
    assert set(results) == {"results", "figures", "disclaimer"}
    allowed_files = {"reproduction.json", "e4_robustness.json", "external_berka.json"}
    for entry in results["results"]:
        assert set(entry) == {"file", "status", "data_source"}
        assert entry["file"] in allowed_files
    assert model["source"] == "artifacts/models/active.json"
    assert "residuals_vnd" not in model
    encoded = json.dumps((results, model), ensure_ascii=False)
    assert str(ROOT.resolve()) not in encoded
    assert not re.search(r"[A-Za-z]:[\\/]|/(?:home|Users)/", encoded)
    for username in (os.getenv("USERNAME"), os.getenv("USER")):
        if username and len(username) >= 4:
            assert username.casefold() not in encoded.casefold()
    print(
        "OK lab: không lộ đường dẫn tuyệt đối, tên người dùng hay dữ liệu ngoài danh sách",
        flush=True,
    )


def demo_counts(database: Path) -> dict[str, int]:
    """Count real rows in the temporary file and verify an active-model alert."""
    connection = sqlite3.connect(database)
    try:
        periods = connection.execute("SELECT id FROM budget_period").fetchall()
        transactions = connection.execute('SELECT COUNT(*) FROM "transaction"').fetchone()[0]
        alerts = connection.execute("SELECT COUNT(*) FROM alert").fetchone()[0]
        active_alert_periods = connection.execute(
            "SELECT COUNT(DISTINCT a.period_id) FROM alert a "
            "JOIN forecast f ON f.id = a.forecast_id WHERE f.method = 'lr'"
        ).fetchone()[0]
        non_exceed = 0
        for (period_id,) in periods:
            total = connection.execute(
                'SELECT COALESCE(SUM(amount_vnd), 0) FROM "transaction" '
                "WHERE period_id = ? AND kind = 'expense'",
                (period_id,),
            ).fetchone()[0]
            limit = connection.execute(
                "SELECT amount_vnd FROM budget_limit WHERE period_id = ? AND scope_key = 0 "
                "ORDER BY version DESC LIMIT 1",
                (period_id,),
            ).fetchone()[0]
            non_exceed += total <= limit
        counts = {
            "periods": len(periods),
            "transactions": transactions,
            "alerts": alerts,
            "active_alert_periods": active_alert_periods,
            "non_exceed_periods": non_exceed,
        }
        assert active_alert_periods >= 1, counts
        assert non_exceed >= 1, counts
        print(f"DEMO_DATA {json.dumps(counts, ensure_ascii=False)}", flush=True)
        return counts
    finally:
        connection.close()


def run_flow(client: httpx.Client, database: Path) -> None:
    """BR01–BR19: verify the main demo path over HTTP and persisted SQLite."""
    checked(client.get("/api/health"), 200, "health")
    page = client.get("/")
    if (
        page.status_code != 200
        or '<script type="module" src="js/main.js"></script>' not in page.text
    ):
        raise RuntimeError(f"frontend: HTTP {page.status_code} hoặc thiếu entrypoint")
    module = client.get("/js/main.js")
    if module.status_code != 200 or "registerRoute" not in module.text:
        raise RuntimeError(f"frontend module: HTTP {module.status_code}")
    print("OK frontend: HTML và ES module qua Uvicorn", flush=True)
    docs = client.get("/docs")
    if (
        docs.status_code != 200
        or "Tài liệu API" not in docs.text
        or "/openapi.json" not in docs.text
    ):
        raise RuntimeError(f"docs: HTTP {docs.status_code} hoặc thiếu chỉ mục API")
    print("OK docs: HTTP 200, chỉ mục API", flush=True)
    email = f"demo-flow-{secrets.token_hex(6)}@example.test"
    password = secrets.token_urlsafe(24)
    seeded = checked(
        client.post("/api/demo/seed", json={"email": email, "password": password}),
        201,
        "demo/seed",
    )
    assert seeded["history_months"] == 6
    period_id = seeded["period_id"]
    login = checked(
        client.post("/api/auth/login", json={"email": email, "password": password}),
        200,
        "auth/login",
    )
    assert login["user_id"] == seeded["user_id"]
    client.headers["Authorization"] = f"Bearer {login['access_token']}"
    me = checked(client.get("/api/me"), 200, "me")
    assert me["id"] == seeded["user_id"]
    limit_path = f"/api/periods/{period_id}/limits"
    limits = checked(client.get(limit_path), 200, "hạn mức ban đầu")
    original_limit = limits[0]["amount_vnd"]
    seeded_transactions = checked(
        client.get(f"/api/periods/{period_id}/transactions"), 200, "giao dịch demo đã sinh"
    )
    seeded_spend_at_close = sum(
        item["amount_vnd"]
        for item in seeded_transactions
        if item["kind"] == "expense" and item["entered_at"][:10] <= "2026-11-30"
    )
    expense = original_limit * 2
    transaction = checked(
        client.post(
            f"/api/periods/{period_id}/transactions",
            json={"txn_date": DEMO_DATE, "amount_vnd": expense, "method": "demo"},
        ),
        201,
        "giao dịch demo",
    )
    assert transaction["amount_vnd"] == expense
    metadata = json.loads((ROOT / "artifacts/models/active.json").read_text(encoding="utf-8"))
    for mark in MARKS:
        advanced = checked(
            client.post("/api/demo/advance", json={"to_mark": True}),
            200,
            f"advance ngày {mark}",
        )
        assert advanced["simulated_today"] == f"2026-11-{mark:02d}"
        assert len(advanced["forecasts"]) == 1
        forecast = advanced["forecasts"][0]
        assert forecast["mark_day"] == mark and forecast["method"] == metadata["method"]
        for limitation in metadata.get("known_limitations") or []:
            assert limitation in forecast["limitations"]
        if metadata.get("calibration_note"):
            assert metadata["calibration_note"] in forecast["limitations"]
        print(
            f"  forecast ngày {mark}: {forecast['point_vnd']} ₫, "
            f"limitations={len(forecast['limitations'])}",
            flush=True,
        )
        if mark == 10:
            alerts = checked(
                client.get("/api/alerts", params={"period_id": period_id}),
                200,
                "xem cảnh báo",
            )
            assert alerts, "Mô hình active không sinh cảnh báo ở ngày 10."
            alert = alerts[0]
            assert alert["forecast_id"] == forecast["id"]
            assert {
                "forecast_vnd",
                "lo80_vnd",
                "hi80_vnd",
                "difference_vnd",
                "top_category",
                "data_as_of",
                "contributions",
            } <= set(alert["details"])
            print(f"  cảnh báo #{alert['id']} có giải thích và contributions", flush=True)
            rejected = checked(
                client.post(
                    f"/api/alerts/{alert['id']}/decision",
                    json={"choice": "reject", "action": "keep", "reason": ""},
                ),
                422,
                "bác bỏ không lý do bị từ chối",
            )
            assert rejected["code"] == "invalid_input"
            new_limit = max(expense, forecast["point_vnd"], original_limit) * 4
            decision = checked(
                client.post(
                    f"/api/alerts/{alert['id']}/decision",
                    json={
                        "choice": "confirm",
                        "action": "adjust_limit",
                        "new_limit_vnd": new_limit,
                    },
                ),
                200,
                "xác nhận và điều chỉnh hạn mức",
            )
            assert decision["new_limit_id"]
            assert len(checked(client.get(limit_path), 200, "hạn mức v2")) == 2
    day_30 = checked(
        client.post("/api/demo/advance", json={"to_mark": True}), 200, "advance ngày 30"
    )
    assert day_30["simulated_today"] == "2026-11-30"
    closed = checked(client.post(f"/api/periods/{period_id}/close"), 200, "đóng kỳ")
    assert closed["total_vnd"] == expense + seeded_spend_at_close
    assert closed["exceed_close"] is False
    reconciliation = checked(
        client.get(f"/api/periods/{period_id}/reconciliation"), 200, "đối chiếu"
    )
    assert reconciliation == closed
    audit = checked(client.get(f"/api/periods/{period_id}/audit"), 200, "truy vết")
    assert sum(event["kind"] == "budget_limit" for event in audit) == 2
    assert any(event["kind"] == "decision" for event in audit)
    verify_lab(client)
    demo_counts(database)


def main() -> int:
    """Migrate an isolated file, run Uvicorn, and always terminate its process tree."""
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    with tempfile.TemporaryDirectory(
        prefix="p4_demo_", dir=ROOT, ignore_cleanup_errors=True
    ) as directory:
        temp_root = Path(directory).resolve()
        if not temp_root.is_relative_to(ROOT.resolve()):
            raise RuntimeError("Thư mục tạm nằm ngoài workspace.")
        relative = temp_root.relative_to(ROOT.resolve())
        database = temp_root / "demo.db"
        log_path = temp_root / "uvicorn.log"
        environment = os.environ.copy()
        environment.update(
            {
                "BUDGET_DATABASE_URL": f"sqlite:///./{(relative / 'demo.db').as_posix()}",
                "DEMO_MODE": "true",
                "DEMO_TODAY": DEMO_DATE,
                "JWT_SECRET": secrets.token_urlsafe(32),
                "PYTHONIOENCODING": "utf-8",
            }
        )
        migration = subprocess.run(
            [sys.executable, "-m", "alembic", "upgrade", "head"],
            cwd=ROOT,
            env=environment,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
        if migration.returncode:
            raise RuntimeError(f"Migration lỗi: {migration.stdout}\n{migration.stderr}")
        print("OK alembic upgrade head trên DB file tạm", flush=True)
        port = free_port()
        flags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
        with log_path.open("w", encoding="utf-8") as log:
            process = subprocess.Popen(
                [
                    sys.executable,
                    "-m",
                    "uvicorn",
                    "app.main:app",
                    "--host",
                    "127.0.0.1",
                    "--port",
                    str(port),
                ],
                cwd=ROOT,
                env=environment,
                stdout=log,
                stderr=subprocess.STDOUT,
                creationflags=flags,
            )
            try:
                with httpx.Client(base_url=f"http://127.0.0.1:{port}", timeout=15) as client:
                    for _ in range(100):
                        if process.poll() is not None:
                            raise RuntimeError("Uvicorn dừng trước khi sẵn sàng.")
                        try:
                            if client.get("/api/health").status_code == 200:
                                break
                        except httpx.TransportError:
                            time.sleep(0.2)
                    else:
                        raise RuntimeError("Uvicorn không sẵn sàng trong 20 giây.")
                    print(f"OK Uvicorn thật trên cổng ngẫu nhiên {port}", flush=True)
                    run_flow(client, database)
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
                print("OK đã dừng tiến trình Uvicorn", flush=True)
    for _ in range(20):
        if not temp_root.exists():
            break
        try:
            shutil.rmtree(temp_root)
        except PermissionError:
            time.sleep(0.5)
    if temp_root.exists():
        raise RuntimeError("Không dọn được thư mục demo tạm sau khi dừng Uvicorn.")
    print("OK đã dọn DB và log tạm", flush=True)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:
        print(f"FAIL demo_flow: {error}", file=sys.stderr)
        raise SystemExit(1) from error
