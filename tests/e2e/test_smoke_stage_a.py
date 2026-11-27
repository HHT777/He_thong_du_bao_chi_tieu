"""P5 Stage A: exercise the real web app in headless Chromium."""

import os
import secrets
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import httpx
import pytest
from playwright.sync_api import sync_playwright


pytestmark = pytest.mark.e2e
ROOT = Path(__file__).resolve().parents[2]
SHOTS = ROOT / "docs" / "screenshots"


def free_port() -> int:
    """Reserve a random loopback port for the isolated test server."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


@pytest.fixture(scope="module")
def demo_server():
    """Migrate a temporary SQLite DB, run Uvicorn, then remove both."""
    with tempfile.TemporaryDirectory(prefix="p5_browser_", dir=ROOT) as directory:
        relative = Path(directory).relative_to(ROOT)
        environment = os.environ.copy()
        environment.update(
            {
                "BUDGET_DATABASE_URL": f"sqlite:///./{(relative / 'demo.db').as_posix()}",
                "DEMO_MODE": "true",
                "DEMO_TODAY": "2026-11-01",
                "JWT_SECRET": secrets.token_urlsafe(32),
                "PYTHONIOENCODING": "utf-8",
            }
        )
        migrated = subprocess.run(
            [sys.executable, "-m", "alembic", "upgrade", "head"],
            cwd=ROOT,
            env=environment,
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )
        assert migrated.returncode == 0, migrated.stdout + migrated.stderr
        port = free_port()
        origin = f"http://127.0.0.1:{port}"
        flags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
        with (Path(directory) / "uvicorn.log").open("w", encoding="utf-8") as log:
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
                with httpx.Client(base_url=origin, timeout=15) as client:
                    for _ in range(100):
                        if process.poll() is not None:
                            pytest.fail("Uvicorn stopped before the browser test")
                        try:
                            if client.get("/api/health").status_code == 200:
                                break
                        except httpx.TransportError:
                            time.sleep(0.2)
                    else:
                        pytest.fail("Uvicorn did not become ready")
                    email = f"p5-{secrets.token_hex(6)}@example.test"
                    password = secrets.token_urlsafe(20)
                    seed = client.post(
                        "/api/demo/seed", json={"email": email, "password": password}
                    )
                    assert seed.status_code == 201, seed.text
                    token = seed.json()["access_token"]
                    advanced = client.post(
                        "/api/demo/advance",
                        headers={"Authorization": f"Bearer {token}"},
                        json={"days": 19},
                    )
                    assert advanced.status_code == 200, advanced.text
                    assert advanced.json()["simulated_today"] == "2026-11-20"
                yield origin, email, password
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


def sign_in(page, origin: str, email: str, password: str) -> None:
    """Use the actual login form instead of injecting a token into the page."""
    page.goto(origin + "/")
    try:
        page.locator("#email").wait_for(timeout=5000)
    except Exception as error:
        raise AssertionError(f"Login did not render: {page.url} {page.content()[:2000]}") from error
    page.get_by_label("Email").fill(email)
    page.get_by_label("Mật khẩu").fill(password)
    page.get_by_role("button", name="Đăng nhập").click()
    page.get_by_role("heading", name="Tổng quan", exact=True).wait_for()
    page.locator(".kpi-card").first.wait_for()


def test_smoke_stage_a(demo_server):
    """Dashboard renders actual snapshots without console, HTTP, or origin failures."""
    origin, email, password = demo_server
    SHOTS.mkdir(parents=True, exist_ok=True)
    console_errors, page_errors, failed_requests, bad_http, external = [], [], [], [], []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        try:
            page = browser.new_page(viewport={"width": 1280, "height": 900}, device_scale_factor=1)
            page.on(
                "console",
                lambda message: console_errors.append(message.text)
                if message.type == "error"
                else None,
            )
            page.on("pageerror", lambda error: page_errors.append(str(error)))
            page.on("requestfailed", lambda request: failed_requests.append(request.url))
            page.on(
                "response",
                lambda response: bad_http.append((response.status, response.url))
                if response.status >= 400
                else None,
            )
            page.on(
                "request",
                lambda request: external.append(request.url)
                if not request.url.startswith(origin + "/")
                else None,
            )
            try:
                sign_in(page, origin, email, password)
            except AssertionError as error:
                raise AssertionError(
                    f"{error}; console={console_errors}; pageerror={page_errors}; http={bad_http}"
                ) from error
            assert page.locator(".kpi-card").count() == 4
            assert (
                page.locator(".demo-label .badge")
                .get_by_text("Dữ liệu demo — mô phỏng", exact=True)
                .is_visible()
            )
            for label in ("Đã chi", "Đã dùng hạn mức", "Dự báo cuối kỳ", "Xác suất vượt"):
                assert page.locator(".kpi-card__label").filter(has_text=label).count() == 1
            assert page.locator("svg.cumulative-chart").count() == 1
            for shape in (
                "path.chart-spent",
                "path.chart-limit",
                "path.chart-band",
                "path.chart-alert",
            ):
                assert page.locator("svg.cumulative-chart " + shape).count() >= 1, shape
            assert page.get_by_text("Cảnh báo cần chú ý").count() == 1
            assert page.get_by_text("Cảnh báo dựa trên dự báo", exact=False).count() >= 1
            assert page.get_by_text("Giới hạn của dự báo").count() == 1
            assert page.locator(".dashboard-grid").is_visible()
            for width, name in (
                (375, "stage_a_375.png"),
                (768, "stage_a_768.png"),
                (1280, "stage_a_1280.png"),
            ):
                page.set_viewport_size({"width": width, "height": 900})
                page.screenshot(path=str(SHOTS / name), full_page=True)
                if width == 375:
                    assert page.get_by_text(
                        "Vuốt ngang để xem hết biểu đồ", exact=False
                    ).is_visible()
                    assert page.locator(".chart-canvas").evaluate(
                        "element => element.scrollWidth > element.clientWidth"
                    )
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (
                    width,
                    page.evaluate("""() => [...document.querySelectorAll('*')]
                      .filter(el => el.getBoundingClientRect().right > innerWidth + 1)
                      .slice(0, 12).map(el => [el.tagName, el.className?.baseVal || el.className,
                        Math.round(el.getBoundingClientRect().right), Math.round(el.scrollWidth)])"""),
                )
            page.get_by_role("button", name="Chuyển sang giao diện tối").click()
            assert page.locator("html").get_attribute("data-theme") == "dark"
            page.screenshot(path=str(SHOTS / "stage_a_1280_dark.png"), full_page=True)
            assert not console_errors, console_errors
            assert not page_errors, page_errors
            assert not failed_requests, failed_requests
            assert not bad_http, bad_http
            assert not external, external
            print(
                "BROWSER_SMOKE_OK screenshots=4 console=0 pageerror=0 requestfailed=0 http400=0 external=0"
            )
        finally:
            browser.close()


def test_error_states_stage_a(demo_server):
    """Wrong password, expired token response, and API 500 stay understandable."""
    origin, email, password = demo_server
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        try:
            page = browser.new_page()
            page.goto(origin + "/")
            page.locator("#email").wait_for(timeout=5000)
            page.get_by_label("Email").fill(email)
            page.get_by_label("Mật khẩu").fill("wrong-password-123")
            page.get_by_role("button", name="Đăng nhập").click()
            error = page.locator(".auth-form__error")
            error.get_by_text("không", exact=False).wait_for()
            assert "không" in error.inner_text().lower() or "sai" in error.inner_text().lower()
            assert "Traceback" not in error.inner_text()
            sign_in(page, origin, email, password)
            page.route(
                "**/api/periods/*/overview",
                lambda route: route.fulfill(
                    status=500,
                    content_type="application/json",
                    body='{"message":"Máy chủ tạm lỗi."}',
                ),
            )
            page.locator("#period-select").select_option(index=0)
            page.get_by_role("button", name="Thử lại").wait_for()
            assert page.get_by_text("Máy chủ tạm lỗi.", exact=True).count() >= 1
            page.unroute("**/api/periods/*/overview")
            page.get_by_role("button", name="Thử lại").click()
            page.locator(".kpi-card").first.wait_for()
            page.route(
                "**/api/periods",
                lambda route: route.fulfill(
                    status=401, content_type="application/json", body='{"message":"Token hết hạn."}'
                ),
            )
            page.locator("#period-select").select_option(index=1)
            page.wait_for_url("**/#/login")
            assert page.get_by_role("button", name="Đăng nhập").is_visible()
            print("BROWSER_ERRORS_OK wrong_password_vi=1 fake_500_retry=1 expired_token_login=1")
        finally:
            browser.close()
