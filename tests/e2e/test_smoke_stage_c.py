"""P5 Stage C: real-browser lab, demo, keyboard, and responsive journeys."""

import os
import secrets
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import httpx
import pytest
from playwright.sync_api import expect, sync_playwright

from test_smoke_stage_a import SHOTS, demo_server as stage_a_demo_server, sign_in
from test_run_migration import free_port, stop


pytestmark = pytest.mark.e2e
ROOT = Path(__file__).resolve().parents[2]
VIEWS = (
    ("dashboard", "Tổng quan"),
    ("transactions", "Giao dịch"),
    ("limits", "Hạn mức"),
    ("categories", "Nhóm chi"),
    ("alerts", "Cảnh báo"),
    ("review", "Rà soát"),
    ("audit", "Truy vết"),
    ("lab", "Phòng thí nghiệm mô hình"),
    ("close-period", "Đóng kỳ & đối chiếu"),
)


@pytest.fixture(scope="module")
def demo_server():
    """Reuse an isolated migrated server with the active demo clock."""
    yield from stage_a_demo_server.__wrapped__()


@pytest.fixture(scope="module")
def no_demo_server():
    """Run a separate migrated instance with demo routes disabled."""
    with tempfile.TemporaryDirectory(prefix="p5_nodemo_", dir=ROOT) as directory:
        relative = Path(directory).relative_to(ROOT)
        environment = os.environ.copy()
        environment["BUDGET_DATABASE_URL"] = f"sqlite:///./{(relative / 'plain.db').as_posix()}"
        environment["DEMO_MODE"] = "false"
        environment["PYTHONIOENCODING"] = "utf-8"
        migrated = subprocess.run(
            [sys.executable, "-m", "alembic", "upgrade", "head"],
            cwd=ROOT,
            env=environment,
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )
        assert migrated.returncode == 0, migrated.stderr
        port = free_port()
        origin = f"http://127.0.0.1:{port}"
        log_path = Path(directory) / "uvicorn.log"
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
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
            )
            try:
                with httpx.Client(base_url=origin, timeout=5) as client:
                    for _ in range(100):
                        if process.poll() is not None:
                            pytest.fail(log_path.read_text(encoding="utf-8"))
                        try:
                            if client.get("/api/health").status_code == 200:
                                break
                        except httpx.TransportError:
                            time.sleep(0.2)
                    else:
                        pytest.fail("Máy chủ không khởi động.")
                yield origin
            finally:
                stop(process, log_path)
        if os.name == "nt":
            time.sleep(1)


def observe(page, origin):
    """Track all browser errors, including favicon requests and external URLs."""
    errors = {"console": [], "page": [], "failed": [], "http": [], "external": []}
    page.on(
        "console",
        lambda message: errors["console"].append(message.text) if message.type == "error" else None,
    )
    page.on("pageerror", lambda error: errors["page"].append(str(error)))
    page.on("requestfailed", lambda request: errors["failed"].append(request.url))
    page.on(
        "response",
        lambda response: errors["http"].append((response.status, response.url))
        if response.status >= 400
        else None,
    )
    page.on(
        "request",
        lambda request: errors["external"].append(request.url)
        if not request.url.startswith(origin + "/")
        else None,
    )
    return errors


def assert_clean(errors):
    assert all(not entries for entries in errors.values()), errors


def seed_account(origin):
    """Create one independent demo owner with credentials for the browser."""
    email = f"stage-c-{secrets.token_hex(6)}@example.test"
    password = secrets.token_urlsafe(20)
    with httpx.Client(base_url=origin, timeout=20) as client:
        response = client.post("/api/demo/seed", json={"email": email, "password": password})
    assert response.status_code == 201, response.text
    return email, password, response.json()


def test_lab_five_api_figures_and_favicon(demo_server):
    """Five formatted DOM numbers must originate from the JSON API, with no request errors."""
    origin, email, password = demo_server
    with httpx.Client(base_url=origin, timeout=15) as client:
        figures = client.get("/api/lab/results").json()["figures"]
    cases = (("S0", "lr"), ("S1", "lr"), ("S2", "rf"), ("S3", "lr"))
    values = [figures["scenarios"][scenario]["wape"][method]["20"] for scenario, method in cases]
    values.append(figures["berka"]["wape"]["lr"]["20"])
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        try:
            page = browser.new_page()
            errors = observe(page, origin)
            sign_in(page, origin, email, password)
            page.locator('.sidebar a[href="#/lab"]').click()
            page.get_by_role("heading", name="Phòng thí nghiệm mô hình", level=1).wait_for()
            expect(page.locator(".view-content .panel")).to_have_count(6)
            for index, value in enumerate(values):
                formatted = page.evaluate(
                    "value => new Intl.NumberFormat('vi-VN', "
                    "{style:'percent', minimumFractionDigits:1, maximumFractionDigits:1})"
                    ".format(value)",
                    value,
                )
                if index < 4:
                    scenario, method = cases[index]
                    row = (
                        page.locator(".view-content .panel")
                        .nth(1)
                        .locator("tbody tr")
                        .filter(has_text=scenario)
                        .filter(has_text=method.upper())
                        .first
                    )
                    assert row.locator("td").nth(4).inner_text() == formatted
                else:
                    row = (
                        page.locator(".view-content .panel")
                        .nth(4)
                        .locator("tbody tr")
                        .filter(has_text="LR")
                        .first
                    )
                    assert row.locator("td").nth(3).inner_text() == formatted
            for label in (
                "Dữ liệu mô phỏng",
                "S1–S3 là giả định",
                "dòng tiền ra tài khoản",
                "mô hình cây tốt hơn LR",
                "mô hình active vẫn là LR",
            ):
                assert label in page.locator(".view-content").inner_text()
            page.get_by_role("button", name="Xem dạng bảng").click()
            assert page.get_by_role("button", name="Xem biểu đồ").is_visible()
            icon = page.request.get(origin + "/favicon.ico")
            assert icon.status == 200 and icon.body()[:4] == b"\x00\x00\x01\x00"
            assert_clean(errors)
            print("LAB_FIVE", [round(value, 8) for value in values])
        finally:
            browser.close()


def test_demo_login_reset_and_regular_owner_visibility(demo_server):
    """Demo seed/reset is deterministic; normal owners never receive demo controls."""
    origin, _, _ = demo_server
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        try:
            page = browser.new_page()
            errors = observe(page, origin)
            page.goto(origin + "/#/login")
            with page.expect_response("**/api/demo/seed") as created:
                page.get_by_role("button", name="Vào bằng tài khoản demo").click()
            first = created.value.json()
            assert created.value.status == 201
            page.get_by_text("Dữ liệu mô phỏng, dùng để trình bày").first.wait_for()
            with page.expect_response("**/api/demo/advance"):
                page.get_by_role("button", name="Đến mốc kế").click()
            with httpx.Client(base_url=origin, timeout=15) as client:
                headers = {"Authorization": f"Bearer {first['access_token']}"}
                initial_alerts = client.get(
                    f"/api/alerts?period_id={first['period_id']}", headers=headers
                ).json()
            for _ in range(2):
                button = page.get_by_role("button", name="Sang ngày kế")
                expect(button).to_be_enabled()
                with page.expect_response("**/api/demo/advance"):
                    button.click()
            with httpx.Client(base_url=origin, timeout=15) as client:
                later_alerts = client.get(
                    f"/api/alerts?period_id={first['period_id']}", headers=headers
                ).json()
            assert [row["id"] for row in later_alerts] == [row["id"] for row in initial_alerts]
            page.get_by_role("button", name="Làm lại dữ liệu demo").click()
            dialog = page.get_by_role("dialog")
            with page.expect_response("**/api/demo/reset") as reset_response:
                dialog.get_by_role("button", name="Làm lại dữ liệu demo").click()
            second = reset_response.value.json()
            assert second["seed_fingerprint"] == first["seed_fingerprint"]
            assert second["simulated_today"] == first["simulated_today"]
            assert second["user_id"] != first["user_id"]
            page.get_by_text("Dữ liệu mô phỏng, dùng để trình bày").first.wait_for()
            assert_clean(errors)

            regular = browser.new_page()
            regular.goto(origin + "/#/register")
            regular.get_by_label("Email").fill(f"regular-{secrets.token_hex(5)}@example.test")
            regular.get_by_label("Mật khẩu").fill("Password1234!")
            regular.get_by_role("button", name="Tạo tài khoản").click()
            regular.get_by_text("Chưa có kỳ ngân sách").wait_for()
            assert regular.get_by_role("button", name="Vào bằng tài khoản demo").count() == 0
            assert regular.locator(".demo-controls").count() == 0
        finally:
            browser.close()


def test_demo_button_absent_when_demo_mode_off(no_demo_server):
    """The ordinary login view has no demo entry point when demo mode is disabled."""
    origin = no_demo_server
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        try:
            page = browser.new_page()
            errors = observe(page, origin)
            with page.expect_response("**/api/health") as health:
                page.goto(origin + "/#/login")
            assert health.value.json()["demo_mode"] is False
            assert page.get_by_role("button", name="Vào bằng tài khoản demo").count() == 0
            assert_clean(errors)
        finally:
            browser.close()


def tab_to(page, selector, limit=60):
    """Reach a control using Tab only and require it to receive real focus."""
    for _ in range(limit):
        if page.locator(selector).evaluate("element => element === document.activeElement"):
            return
        page.keyboard.press("Tab")
    raise AssertionError(f"Cannot reach {selector} by Tab")


def test_keyboard_focus_trap_escape_and_navigation(demo_server):
    """Keyboard-only login, navigation, modal focus trap, Escape, and focus return."""
    origin, email, password = demo_server
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        try:
            page = browser.new_page()
            page.goto(origin + "/#/login")
            tab_to(page, "#email")
            page.keyboard.type(email)
            tab_to(page, "#password")
            page.keyboard.type(password)
            tab_to(page, 'button[type="submit"]')
            page.keyboard.press("Enter")
            page.get_by_role("heading", name="Tổng quan", level=1).wait_for()
            tab_to(page, '.sidebar a[href="#/lab"]')
            page.keyboard.press("Enter")
            page.get_by_role("heading", name="Phòng thí nghiệm mô hình", level=1).wait_for()
            tab_to(page, '.sidebar a[href="#/dashboard"]')
            page.keyboard.press("Enter")
            page.get_by_role("button", name="Làm lại dữ liệu demo").wait_for()
            tab_to(page, ".demo-controls button:last-of-type")
            page.keyboard.press("Enter")
            dialog = page.get_by_role("dialog")
            expect(dialog).to_be_visible()
            for _ in range(8):
                page.keyboard.press("Tab")
                assert dialog.evaluate("element => element.contains(document.activeElement)")
            page.keyboard.press("Escape")
            expect(dialog).to_have_count(0)
            assert page.locator(".demo-controls button:last-of-type").evaluate(
                "element => element === document.activeElement"
            )
            tab_to(page, '.sidebar a[href="#/transactions"]')
            page.keyboard.press("Enter")
            page.locator("#txn-amount").wait_for()
            tab_to(page, "#txn-amount")
            page.keyboard.type("12345")
            tab_to(page, '.view-content form button[type="submit"]')
            page.keyboard.press("Enter")
            expect(page.locator("#txn-amount")).to_have_value("")
            tab_to(page, '.sidebar a[href="#/alerts"]')
            page.keyboard.press("Enter")
            page.get_by_role("button", name="Quyết định").wait_for()
            tab_to(page, ".data-table tbody tr button")
            page.keyboard.press("Enter")
            dialog = page.get_by_role("dialog")
            tab_to(page, "#decision-choice")
            page.keyboard.press("ArrowDown")
            tab_to(page, 'dialog button[type="submit"]')
            page.keyboard.press("Enter")
            expect(dialog.locator("#decision-reason-error")).to_contain_text("Vui lòng nhập lý do")
            page.keyboard.press("Escape")
            tab_to(page, '.sidebar a[href="#/dashboard"]')
            page.keyboard.press("Enter")
            for mark in (25, 30):
                page.get_by_role("button", name="Đến mốc kế").wait_for()
                tab_to(page, ".demo-controls button:nth-of-type(2)")
                with page.expect_response("**/api/demo/advance") as advanced:
                    page.keyboard.press("Enter")
                assert advanced.value.json()["simulated_today"].endswith(f"-{mark:02d}")
            tab_to(page, ".demo-controls button:nth-of-type(3)")
            page.keyboard.press("Enter")
            tab_to(page, '.sidebar a[href="#/close-period"]')
            page.keyboard.press("Enter")
            page.get_by_text("Vượt theo hạn mức khi đóng kỳ").wait_for()
            tab_to(page, '.sidebar a[href="#/audit"]')
            page.keyboard.press("Enter")
            page.locator(".audit-list li").first.wait_for()
        finally:
            browser.close()


def test_all_views_responsive_screenshots(demo_server):
    """Every Stage A-C screen stays within viewport at 375, 768, and 1280 pixels."""
    origin, _, _ = demo_server
    email, password, seeded = seed_account(origin)
    headers = {"Authorization": f"Bearer {seeded['access_token']}"}
    with httpx.Client(base_url=origin, timeout=20) as client:
        advanced = client.post("/api/demo/advance", headers=headers, json={"days": 19})
        assert advanced.status_code == 200
    SHOTS.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        try:
            page = browser.new_page()
            errors = observe(page, origin)
            sign_in(page, origin, email, password)
            for width in (375, 768, 1280):
                page.set_viewport_size({"width": width, "height": 812})
                for path, heading in VIEWS[:-1]:
                    page.evaluate("path => { location.hash = '#/' + path }", path)
                    page.get_by_role("heading", name=heading, level=1).wait_for()
                    expect(page.locator(".skeleton")).to_have_count(0)
                    dimensions = page.evaluate(
                        "({scroll: document.documentElement.scrollWidth, "
                        "client: document.documentElement.clientWidth})"
                    )
                    assert dimensions["scroll"] <= dimensions["client"], (path, width, dimensions)
                    page.screenshot(path=str(SHOTS / f"stage_c_{path}_{width}.png"), full_page=True)
            with httpx.Client(base_url=origin, timeout=20) as client:
                finished = client.post("/api/demo/advance", headers=headers, json={"days": 10})
                assert finished.status_code == 200
                closed = client.post(f"/api/periods/{seeded['period_id']}/close", headers=headers)
                assert closed.status_code == 200
            for width in (375, 768, 1280):
                page.set_viewport_size({"width": width, "height": 812})
                page.evaluate("location.hash = '#/close-period'")
                page.get_by_text("Vượt theo hạn mức khi đóng kỳ").wait_for()
                dimensions = page.evaluate(
                    "({scroll: document.documentElement.scrollWidth, "
                    "client: document.documentElement.clientWidth})"
                )
                assert dimensions["scroll"] <= dimensions["client"], (width, dimensions)
                page.screenshot(
                    path=str(SHOTS / f"stage_c_close-period_{width}.png"), full_page=True
                )
            assert_clean(errors)
            print("RESPONSIVE_OK 9 screens × 3 widths")
        finally:
            browser.close()


def test_full_journey_registration_to_reconciliation(demo_server):
    """One browser journey covers owner onboarding then isolated demo-clock workflow."""
    origin, _, _ = demo_server
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        try:
            page = browser.new_page(viewport={"width": 1280, "height": 900})
            errors = observe(page, origin)
            page.goto(origin + "/#/register")
            page.get_by_label("Email").fill(f"journey-{secrets.token_hex(5)}@example.test")
            page.get_by_label("Mật khẩu").fill("Password1234!")
            page.get_by_role("button", name="Tạo tài khoản").click()
            page.get_by_text("Chưa có kỳ ngân sách").wait_for()
            page.get_by_role("link", name="Tạo kỳ ngân sách").click()
            page.get_by_role("button", name="Tạo kỳ ngân sách").click()
            page.locator("#new-period-year").fill("2026")
            page.locator("#new-period-month").fill("11")
            page.get_by_role("dialog").get_by_role("button", name="Tạo kỳ ngân sách").click()
            page.locator("#limit-amount").fill("5000000")
            page.get_by_role("button", name="Thêm phiên bản hạn mức").click()
            page.get_by_text("5.000.000", exact=False).first.wait_for()
            page.locator('.sidebar a[href="#/transactions"]').click()
            for index in range(2):
                page.locator("#txn-date").fill("2026-11-01")
                page.locator("#txn-amount").fill("123456")
                page.locator("#txn-method").fill("Kiểm thử hành trình")
                with page.expect_response(
                    lambda response: response.url.endswith("/transactions")
                    and response.request.method == "POST"
                ) as result:
                    page.get_by_role("button", name="Ghi giao dịch").click()
                assert result.value.status == (201 if index == 0 else 409)
                if index == 1:
                    page.get_by_role("dialog").get_by_role(
                        "button", name="Vẫn ghi giao dịch"
                    ).click()
                    expect(page.locator("#txn-amount")).to_have_value("")
            page.locator(".sidebar__footer button").click()
            with page.expect_response("**/api/demo/seed") as seeded:
                page.get_by_role("button", name="Vào bằng tài khoản demo").click()
            assert seeded.value.status == 201
            for mark in (10, 15, 20):
                with page.expect_response("**/api/demo/advance") as advanced:
                    page.get_by_role("button", name="Đến mốc kế").click()
                assert advanced.value.json()["simulated_today"].endswith(f"-{mark:02d}")
                expect(page.get_by_role("button", name="Đến mốc kế")).to_be_enabled()
            page.get_by_text("Cảnh báo dựa trên dự báo", exact=False).wait_for()
            page.locator('.sidebar a[href="#/alerts"]').click()
            page.get_by_role("button", name="Quyết định").click()
            dialog = page.get_by_role("dialog")
            dialog.locator("#decision-choice").select_option("reject")
            dialog.get_by_role("button", name="Lưu quyết định").click()
            expect(dialog.locator("#decision-reason-error")).to_contain_text("Vui lòng nhập lý do")
            dialog.locator("#decision-choice").select_option("confirm")
            dialog.locator("#decision-action").select_option("adjust_limit")
            dialog.locator("#decision-new-limit").fill("9000000")
            dialog.get_by_role("button", name="Lưu quyết định").click()
            page.locator('.sidebar a[href="#/limits"]').click()
            page.get_by_text("9.000.000", exact=False).first.wait_for()
            page.locator('.sidebar a[href="#/dashboard"]').click()
            for mark in (25, 30):
                with page.expect_response("**/api/demo/advance") as advanced:
                    page.get_by_role("button", name="Đến mốc kế").click()
                assert advanced.value.json()["simulated_today"].endswith(f"-{mark:02d}")
                expect(page.get_by_role("button", name="Đến mốc kế")).to_be_enabled()
            page.get_by_role("button", name="Đóng kỳ demo").click()
            page.locator('.sidebar a[href="#/close-period"]').click()
            page.get_by_text("Vượt theo hạn mức khi đóng kỳ").wait_for()
            page.get_by_text("Vượt theo hạn mức lúc cảnh báo").wait_for()
            page.locator('.sidebar a[href="#/audit"]').click()
            page.locator(".audit-list li").first.wait_for()
            assert not errors["failed"] and not errors["page"] and not errors["external"]
            assert len(errors["http"]) == 1 and errors["http"][0][0] == 409, errors
            assert all("409" in item for item in errors["console"]), errors
            print("FULL_JOURNEY_OK register→period→limit→duplicate→10/15/20→alert→30→close→audit")
        finally:
            browser.close()
