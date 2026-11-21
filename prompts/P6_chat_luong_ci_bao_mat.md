# P6 — Chất lượng, bảo mật, CI/CD, đóng gói

**Mục tiêu:** biến repo thành sản phẩm đáng tin: pipeline tự động, kiểm tra truy vết BR→mã→test, bảo mật cơ bản, chạy lại một lệnh. Tiền đề: P0–P5.

## Việc cần làm
1. **CI** `.github/workflows/ci.yml` (Python 3.11 và 3.12; cache pip): `lint` (ruff check + format check), `typecheck` (mypy cho `src/ngansach`, `app/domain`), `test` (pytest + coverage, ngưỡng: `app/domain` ≥ 90%, `src/ngansach` ≥ 85%, tổng ≥ 80%), `web-unit` (`node --test`), `e2e` (Playwright chromium; upload ảnh chụp khi lỗi), `exp-quick` (`make exp-quick`, kiểm schema JSON), job `nightly` chạy `pytest -m slow` + `reproduce`. Artifact: báo cáo coverage, kết quả thực nghiệm rút gọn.
2. **Truy vết** `scripts/check_traceability.py` + `tests/test_traceability.py`: mỗi BR01–BR19 phải xuất hiện trong ≥1 docstring mã **và** ≥1 test (hoặc `N/A` có lý do trong `docs/traceability.md`); mỗi UC xuất hiện trong `docs/traceability.md` ánh xạ tới endpoint/màn hình/test. Tự sinh `docs/traceability.md` dạng bảng BR → mã → test.
3. **Kiểm tra số liệu tài liệu** `scripts/check_numbers.py`: mọi số trong `docs/generated/*.md` phải sinh từ JSON qua template (Jinja2) — cấm số gõ tay; script so khớp và báo lệch.
4. **Bảo mật**: băm mật khẩu argon2; JWT hết hạn + khóa từ `.env` (không có giá trị mặc định ở môi trường production, app từ chối khởi động nếu thiếu); header an toàn (CSP chặt, `X-Content-Type-Options`, `Referrer-Policy`); CORS chặt; giới hạn kích thước body; giới hạn tần suất đăng nhập đơn giản; không log dữ liệu nhạy cảm; test: truy cập không token → 401, token hết hạn, truy cập chéo người dùng, đầu vào quá dài/Unicode lạ, SQL ký tự đặc biệt. Chạy `pip-audit` (nếu có mạng) và ghi kết quả vào `docs/security.md`.
5. **Đóng gói**: `Dockerfile` (multi-stage, user không root, healthcheck) + `docker-compose.yml` (volume cho SQLite, `DEMO_MODE` bật/tắt); `Makefile` thêm `make all` = setup → check → exp-quick → e2e; `make demo` = seed + run.
6. **Pre-commit** (ruff, kiểm tra file lớn, chặn commit `data/external/`, `*.db`, `.env`).
7. **Hiệu năng cơ bản**: seed 12 tháng × 200 giao dịch/tháng, các endpoint `overview`, `transactions`, `forecasts/run` < 200 ms trên máy thường (test ngưỡng rộng, không flaky).

## Tiêu chí hoàn thành
- [ ] Pipeline CI xanh trên nhánh chính (nêu rõ phần nào chưa chạy được cục bộ).
- [ ] `docs/traceability.md` không còn BR/UC "mồ côi".
- [ ] `make all` chạy từ máy sạch.
- [ ] `docs/security.md` liệt kê kiểm tra đã làm và rủi ro còn lại.

## Không được làm
Không hạ ngưỡng coverage để CI xanh; không `# noqa`/`type: ignore` tràn lan (mỗi chỗ có chú thích lý do).
