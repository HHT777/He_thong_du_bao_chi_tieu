"""P5 Stage B: each new view and the main business workflow in real Chromium."""

import httpx
import pytest
import secrets
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from playwright.sync_api import expect, sync_playwright

from test_smoke_stage_a import SHOTS, demo_server as stage_a_demo_server, sign_in


pytestmark = pytest.mark.e2e


@pytest.fixture(scope="module")
def demo_server():
    """Reuse the Stage A temporary server setup under either pytest collection order."""
    yield from stage_a_demo_server.__wrapped__()


def observe(page):
    """Capture browser, network, and origin failures for one view."""
    errors = {"console": [], "page": [], "failed": [], "http": [], "external": []}
    origin = page.url.split("/#", 1)[0].rstrip("/")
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


@pytest.mark.parametrize(
    "path,title",
    [
        ("transactions", "Giao dịch"),
        ("limits", "Hạn mức"),
        ("categories", "Nhóm chi"),
        ("alerts", "Cảnh báo"),
        ("review", "Rà soát"),
        ("close-period", "Đóng kỳ & đối chiếu"),
        ("audit", "Truy vết"),
    ],
)
def test_each_stage_b_view_has_clean_browser_load(demo_server, path, title):
    """Every new view loads owner data without JS, HTTP, or origin errors."""
    origin, email, password = demo_server
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        try:
            page = browser.new_page()
            sign_in(page, origin, email, password)
            errors = observe(page)
            page.locator(f'.sidebar a[href="#/{path}"]').click()
            page.get_by_role("heading", name=title, exact=True, level=1).wait_for()
            page.locator(".view-content .panel").first.wait_for()
            assert page.locator("#period-select").is_visible()
            assert all(not values for values in errors.values()), (path, errors)
            print(f"VIEW_OK {path}")
        finally:
            browser.close()


def test_stage_b_transaction_decision_close_and_audit_flow(demo_server):
    """Exercise duplicate confirmation, BR14, BR02, review, close, and audit via UI."""
    origin, email, password = demo_server
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        try:
            page = browser.new_page(viewport={"width": 1280, "height": 900})
            sign_in(page, origin, email, password)
            errors = observe(page)
            page.locator('.sidebar a[href="#/transactions"]').click()
            page.locator("#txn-amount").wait_for()
            for index in range(2):
                page.locator("#txn-date").fill("2026-11-20")
                page.locator("#txn-amount").fill("1234567")
                page.locator("#txn-method").fill("Kiểm thử giao diện")
                with page.expect_response(
                    lambda response: response.url.endswith("/transactions")
                    and response.request.method == "POST"
                ) as created:
                    page.get_by_role("button", name="Ghi giao dịch").click()
                assert created.value.status == (201 if index == 0 else 409), created.value.text()
                if index == 1:
                    with page.expect_response(
                        lambda response: response.url.endswith("/transactions")
                        and response.request.method == "POST"
                    ) as confirmed:
                        page.get_by_role("dialog").get_by_role(
                            "button", name="Vẫn ghi giao dịch"
                        ).click()
                    assert confirmed.value.status == 201
                expect(page.locator("#txn-amount")).to_have_value("")
            page.locator("#txn-search").fill("Kiểm thử giao diện")
            expect(page.locator(".data-table tbody tr")).to_have_count(2)
            page.locator(".data-table tbody tr").first.get_by_role("button", name="Sửa").click()
            page.locator("#edit-amount").fill("1234568")
            page.get_by_role("dialog").get_by_role("button", name="Lưu").click()
            expect(page.locator("#txn-search")).to_have_value("")
            page.locator("#txn-search").fill("Kiểm thử giao diện")
            expect(page.locator(".data-table tbody tr")).to_have_count(2)
            page.locator(".data-table tbody tr").nth(1).get_by_role("button", name="Xóa").click()
            page.get_by_role("dialog").get_by_role("button", name="Xóa").click()
            expect(page.locator("#txn-search")).to_have_value("")
            page.locator("#txn-search").fill("Kiểm thử giao diện")
            expect(page.locator(".data-table tbody tr")).to_have_count(1)

            page.locator('.sidebar a[href="#/categories"]').click()
            page.locator("#category-name").fill("Giáo dục")
            page.get_by_role("button", name="Thêm nhóm chi").click()
            category_row = page.locator(".data-table tbody tr").filter(has_text="Giáo dục")
            category_row.wait_for()
            category_row.get_by_role("button", name="Sửa").click()
            page.locator("#category-edit-name").fill("Giáo dục mới")
            page.get_by_role("dialog").get_by_role("button", name="Lưu").click()
            category_row = page.locator(".data-table tbody tr").filter(has_text="Giáo dục mới")
            category_row.wait_for()
            category_row.get_by_role("button", name="Lưu trữ nhóm chi").click()
            page.get_by_role("dialog").get_by_role("button", name="Lưu trữ nhóm chi").click()
            page.locator(".data-table tbody tr").filter(has_text="Giáo dục mới").get_by_text(
                "Đã lưu trữ"
            ).wait_for()

            page.locator('.sidebar a[href="#/alerts"]').click()
            page.get_by_role("button", name="Quyết định").click()
            dialog = page.get_by_role("dialog")
            dialog.locator("#decision-choice").select_option("reject")
            dialog.get_by_role("button", name="Lưu quyết định").click()
            assert dialog.locator("#decision-reason-error").inner_text() == "Vui lòng nhập lý do."
            dialog.locator("#decision-choice").select_option("confirm")
            dialog.locator("#decision-action").select_option("adjust_limit")
            dialog.locator("#decision-new-limit").fill("9000000")
            dialog.get_by_role("button", name="Lưu quyết định").click()
            page.get_by_text("Đã xử lý", exact=True).wait_for()

            page.locator('.sidebar a[href="#/limits"]').click()
            page.locator(".data-table tbody tr").nth(1).wait_for()
            assert page.locator(".data-table tbody tr").count() >= 2
            assert page.get_by_text("9.000.000", exact=False).count() >= 1
            page.locator("#limit-scope").select_option(label="Ăn uống")
            page.locator("#limit-amount").fill("10000000")
            page.get_by_role("button", name="Thêm phiên bản hạn mức").click()
            page.get_by_text("Lưu ý BR02").wait_for()

            page.locator('.sidebar a[href="#/transactions"]').click()
            page.locator("#txn-amount").fill("25000000")
            page.locator("#txn-date").fill("2026-11-20")
            page.locator("#txn-method").fill("Khoản lớn cần rà soát")
            page.get_by_role("button", name="Ghi giao dịch").click()
            page.locator('.sidebar a[href="#/review"]').click()
            page.get_by_role("button", name="Đã rà soát").first.wait_for()
            page.get_by_role("button", name="Đã rà soát").first.click()

            with httpx.Client(base_url=origin, timeout=15) as client:
                login = client.post("/api/auth/login", json={"email": email, "password": password})
                assert login.status_code == 200
                advanced = client.post(
                    "/api/demo/advance",
                    headers={"Authorization": f"Bearer {login.json()['access_token']}"},
                    json={"days": 10},
                )
                assert advanced.status_code == 200
                assert advanced.json()["simulated_today"] == "2026-11-30"
            page.locator('.sidebar a[href="#/close-period"]').click()
            page.get_by_role("button", name="Đóng kỳ này").click()
            page.get_by_text("Vượt theo hạn mức khi đóng kỳ").wait_for()
            assert page.get_by_text("Vượt theo hạn mức lúc cảnh báo").count() == 1
            assert page.get_by_text("Sai số từng dự báo").count() == 1
            page.locator('.sidebar a[href="#/audit"]').click()
            page.locator(".audit-list li").first.wait_for()
            timestamps = page.locator(".audit-list li").evaluate_all(
                "items => items.map(item => item.dataset.at)"
            )
            assert timestamps == sorted(timestamps)
            assert len(timestamps) >= 3
            assert not errors["page"], errors
            assert not errors["failed"], errors
            assert not errors["external"], errors
            assert all(
                status == 409 and "/transactions" in url for status, url in errors["http"]
            ), errors
            assert len(errors["http"]) == 1, errors
            assert all("409" in message for message in errors["console"]), errors
            print(
                "WORKFLOW_OK duplicate=1 reject_inline=1 limit_version=1 br02=1 review=1 close=1 audit=1"
            )
        finally:
            browser.close()


def test_mobile_bottom_navigation_does_not_cover_last_content(demo_server):
    """The last dashboard card remains above the fixed mobile tab bar at scroll end."""
    origin, email, password = demo_server
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        try:
            page = browser.new_page(viewport={"width": 375, "height": 812}, device_scale_factor=1)
            sign_in(page, origin, email, password)
            page.evaluate("window.scrollTo(0, document.documentElement.scrollHeight)")
            page.wait_for_timeout(200)
            last = page.locator(".dashboard-grid > .panel").last.bounding_box()
            nav = page.locator(".mobile-nav").bounding_box()
            assert last and nav
            assert last["y"] + last["height"] < nav["y"], (last, nav)
            SHOTS.mkdir(parents=True, exist_ok=True)
            page.screenshot(path=str(SHOTS / "stage_b_375_bottom.png"))
            print("MOBILE_BOTTOM_OK 375px")
        finally:
            browser.close()


def test_new_account_can_create_period_and_first_limit(demo_server):
    """A fresh owner can reach UC01 from the dashboard empty state."""
    origin, _, _ = demo_server
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        try:
            page = browser.new_page()
            page.goto(origin + "/")
            page.get_by_role("link", name="Tạo tài khoản").click()
            page.get_by_role("heading", name="Tạo tài khoản", exact=True).wait_for()
            page.get_by_label("Email").fill(f"new-{secrets.token_hex(6)}@example.test")
            page.get_by_label("Mật khẩu").fill("safe-password-123")
            requests = []
            page.on(
                "request",
                lambda request: requests.append(request.url)
                if "/api/auth/register" in request.url
                else None,
            )
            try:
                with page.expect_response(
                    lambda response: response.url.endswith("/api/auth/register")
                ) as registered:
                    page.get_by_role("button", name="Tạo tài khoản").click()
            except PlaywrightTimeoutError as error:
                state = page.locator("form").evaluate(
                    "form => ({valid: form.checkValidity(), email: form.querySelector('#email').value, "
                    "passwordLength: form.querySelector('#password').value.length})"
                )
                pytest.fail(
                    f"register timeout: url={page.url} state={state} requests={requests} "
                    f"error={page.locator('.auth-form__error').inner_text()} {error}"
                )
            assert registered.value.status == 201, registered.value.text()
            try:
                page.get_by_text("Chưa có kỳ ngân sách").wait_for(timeout=5000)
            except Exception as error:
                raise AssertionError(f"Onboarding: {page.url} {page.content()[:2500]}") from error
            page.get_by_role("link", name="Tạo kỳ ngân sách").click()
            page.get_by_role("button", name="Tạo kỳ ngân sách").click()
            page.locator("#new-period-year").fill("2026")
            page.locator("#new-period-month").fill("11")
            page.get_by_role("dialog").get_by_role("button", name="Tạo kỳ ngân sách").click()
            page.locator("#limit-amount").fill("5000000")
            page.get_by_role("button", name="Thêm phiên bản hạn mức").click()
            page.get_by_text("5.000.000", exact=False).first.wait_for()
            print("NEW_ACCOUNT_OK period=1 total_limit=1")
        finally:
            browser.close()


def test_closed_demo_history_without_reconciliation_has_clear_empty_state(demo_server):
    """Preexisting demo history has no close snapshot; the UI explains that 404 state."""
    origin, email, password = demo_server
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        try:
            page = browser.new_page()
            sign_in(page, origin, email, password)
            page.locator('.sidebar a[href="#/close-period"]').click()
            page.locator("#period-select").select_option(index=0)
            page.get_by_text(
                "Kỳ này đã đóng trước khi có chức năng đối chiếu", exact=False
            ).wait_for()
        finally:
            browser.close()
