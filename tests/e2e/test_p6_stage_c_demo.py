"""P6 Stage C: repeated real-browser demo controls and clear 429 feedback."""

import pytest
from playwright.sync_api import expect, sync_playwright

from test_smoke_stage_a import demo_server as stage_a_demo_server
from test_smoke_stage_c import assert_clean, observe


pytestmark = pytest.mark.e2e


@pytest.fixture(scope="module")
def demo_server():
    """Use a migrated temporary SQLite database and real Uvicorn."""
    yield from stage_a_demo_server.__wrapped__()


def test_repeated_demo_login_and_reset_do_not_hit_login_limit(demo_server):
    """Six UI seeds and six UI resets remain usable without a 429 or console errors."""
    origin, _, _ = demo_server
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        try:
            page = browser.new_page(viewport={"width": 1280, "height": 900})
            errors = observe(page, origin)
            page.goto(origin + "/#/login")
            fingerprint = None
            for index in range(6):
                with page.expect_response("**/api/demo/seed") as seeded:
                    page.get_by_role("button", name="Vào bằng tài khoản demo").click()
                assert seeded.value.status == 201, seeded.value.text()
                payload = seeded.value.json()
                fingerprint = fingerprint or payload["seed_fingerprint"]
                assert payload["seed_fingerprint"] == fingerprint
                page.get_by_text("Dữ liệu mô phỏng, dùng để trình bày").first.wait_for()
                if index == 0:
                    for _ in range(6):
                        page.get_by_role("button", name="Làm lại dữ liệu demo").click()
                        dialog = page.get_by_role("dialog")
                        with page.expect_response("**/api/demo/reset") as reset:
                            dialog.get_by_role("button", name="Làm lại dữ liệu demo").click()
                        assert reset.value.status == 201, reset.value.text()
                        assert reset.value.json()["seed_fingerprint"] == fingerprint
                        dialog.wait_for(state="hidden")
                page.get_by_role("button", name="Đăng xuất").click()
                page.get_by_role("button", name="Vào bằng tài khoản demo").wait_for()
            assert_clean(errors)
            print("DEMO_REPEAT seed=6 reset=6 http429=0")
        finally:
            browser.close()


def test_demo_429_stays_on_login_with_vietnamese_feedback(demo_server):
    """An intentional 429 shows a readable error, then the demo button can retry."""
    origin, _, _ = demo_server
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        try:
            page = browser.new_page()
            page_errors = []
            console_errors = []
            page.on("pageerror", lambda error: page_errors.append(str(error)))
            page.on(
                "console",
                lambda message: console_errors.append(message.text)
                if message.type == "error"
                else None,
            )
            page.add_init_script(
                """(() => {
                  const realFetch = window.fetch.bind(window);
                  let once = true;
                  window.fetch = (path, options) => {
                    if (once && String(path).endsWith('/api/demo/seed')) {
                      once = false;
                      return Promise.resolve(new Response(
                        JSON.stringify({code: 'rate_limited', message: 'Retry later'}),
                        {status: 429, headers: {'Content-Type': 'application/json'}}));
                    }
                    return realFetch(path, options);
                  };
                })();"""
            )
            page.goto(origin + "/#/login")
            page.get_by_role("button", name="Vào bằng tài khoản demo").click()
            expect(page.get_by_role("alert")).to_have_text(
                "Thao tác quá nhiều lần. Vui lòng chờ một phút rồi thử lại."
            )
            assert page_errors == []
            assert console_errors == []
            with page.expect_response("**/api/demo/seed") as seeded:
                page.get_by_role("button", name="Vào bằng tài khoản demo").click()
            assert seeded.value.status == 201
            page.get_by_text("Dữ liệu mô phỏng, dùng để trình bày").first.wait_for()
        finally:
            browser.close()
