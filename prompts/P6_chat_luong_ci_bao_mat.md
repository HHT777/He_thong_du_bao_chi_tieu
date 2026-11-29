P6 — Chất lượng, bảo mật, CI, đóng gói (bản đã gắn bối cảnh và chia chặng)

Cách dùng: Codex đọc AGENTS.md và file này, chỉ làm đúng chặng được giao (A, B hoặc C), dừng ở ranh giới sạch, KHÔNG tự sang chặng sau, KHÔNG merge.

Bối cảnh đã chốt (từ P0–P5)
Đã merge: P1–P5 (tag p5-frontend). Backend FastAPI + SQLite + Alembic; frontend ES modules phục vụ bởi StaticFiles; python scripts/tasks.py check xanh (108 test nhanh), pytest -m e2e 22 test (cần Chromium, chạy ngoài sandbox), node --test web/tests 18 test, scripts/demo_flow.py.
Test e2e chạy app thật (kể cả 3 test migration, DB mới) nên không thuộc check. CI phải chạy riêng nhóm e2e, nếu không chúng không bao giờ chạy tự động.
Rủi ro đã biết: test đăng ký Chặng B từng timeout khi chạy chung với nhóm e2e (chạy riêng thì xanh). Phải tìm nguyên nhân gốc (ví dụ chi phí băm argon2 trong test, tranh chấp cổng/DB), sửa cho ổn định; không chỉ tăng timeout. Với test, dùng tham số argon2 nhẹ qua cấu hình test, KHÔNG đổi tham số production.
/docs, /redoc, /openapi.json đang công khai: ở ENV=production phải tắt hoặc yêu cầu xác thực; có test cả hai chế độ.
Mục 3 của đặc tả bên dưới (check_numbers.py) thuộc P7, bỏ qua ở P6.
Môi trường: Windows; sandbox chặn tiến trình song song và Playwright; không cài gói qua mạng; Docker, GitHub Actions, pip-audit có thể không chạy được cục bộ: ghi rõ "chưa chạy: lý do" và để người dùng chạy tay, KHÔNG đoán kết quả.
Số quyết định mới: dùng số tiếp theo còn trống trong docs/decisions/.
Phân chặng (mỗi chặng commit riêng; python scripts/tasks.py check xanh mới báo xong)

Chặng A — CI, ổn định test, truy vết: sửa test chập chờn (nguyên nhân gốc, chạy lặp 5 lần cả nhóm e2e để chứng minh ổn định); .github/workflows/ci.yml (lint, typecheck, test + coverage, web-unit, e2e có upload ảnh khi lỗi, exp-quick, nightly cho pytest -m slow); scripts/check_traceability.py + tests/test_traceability.py + sinh docs/traceability.md; pre-commit; kiểm tra "máy sạch" (script tạo thư mục tạm, chạy setup, run, đăng ký, rồi dọn). Kiểm tra cú pháp YAML bằng thư viện, ghi rõ CI chưa chạy trên GitHub.
Chặng B — Bảo mật: header an toàn (CSP chặt phù hợp ES modules, không inline), CORS chặt, giới hạn tần suất đăng nhập, tắt /docs//redoc//openapi.json ở production, JWT từ .env, không log dữ liệu nhạy cảm; test: không token 401, token hết hạn, ký sai, đầu vào quá dài/Unicode lạ, ký tự SQL đặc biệt, rate limit; kiểm tra đột biến 3 điểm (bỏ header, bỏ giới hạn tần suất, bật /docs ở production) rồi hoàn nguyên.
Chặng C — Đóng gói và hoàn thiện: Dockerfile đa tầng + docker-compose.yml + healthcheck, make all/tasks.py all, tasks.py demo, kiểm thử hiệu năng ngưỡng rộng, docs/security.md (đã làm, chưa làm, rủi ro còn lại, pip-audit nếu có mạng).

Báo cáo cuối mỗi chặng (≤ 25 dòng): lệnh thật đã chạy + kết quả; việc chưa chạy (lý do); rủi ro; điều kiện sang chặng sau.

Tiết kiệm token (bắt buộc, không được đánh đổi chất lượng hay sự trung thực)
Không đọc lại toàn bộ file đã biết; dùng Select-String hoặc đọc theo khoảng dòng. Không in cả file khi chỉ cần vài dòng.
Không in toàn bộ đầu ra lệnh dài: chỉ lấy dòng kết quả, số test, lỗi đầu tiên và 10 dòng quanh nó.
Chạy kiểm tra hẹp trước, chạy python scripts/tasks.py check đầy đủ một lần ở cuối; không lặp lại lệnh đã xanh nếu mã không đổi.
Không viết lại file khi chỉ sửa vài dòng; không tạo tài liệu, ảnh hay test ngoài phạm vi yêu cầu; không giải thích lại quyết định đã ghi (chỉ dẫn số quyết định).
Báo cáo cuối đúng định dạng và số dòng, gạch đầu dòng ngắn, không lặp đề bài, không lời dẫn.
Việc chưa chạy được: một dòng "chưa chạy: lý do". Không đoán kết quả để tiết kiệm.
Đặc tả chi tiết (áp dụng cho cả ba chặng)

Mục tiêu: biến repo thành sản phẩm đáng tin: pipeline tự động, kiểm tra truy vết BR→mã→test, bảo mật cơ bản, chạy lại một lệnh. Tiền đề: P0–P5.

Việc cần làm
CI .github/workflows/ci.yml (Python 3.11 và 3.12; cache pip): lint (ruff check + format check), typecheck (mypy cho src/ngansach, app/domain), test (pytest + coverage, ngưỡng: app/domain ≥ 90%, src/ngansach ≥ 85%, tổng ≥ 80%), web-unit (node --test), e2e (Playwright chromium; upload ảnh chụp khi lỗi), exp-quick (make exp-quick, kiểm schema JSON), job nightly chạy pytest -m slow + reproduce. Artifact: báo cáo coverage, kết quả thực nghiệm rút gọn.
Truy vết scripts/check_traceability.py + tests/test_traceability.py: mỗi BR01–BR19 phải xuất hiện trong ≥1 docstring mã và ≥1 test (hoặc N/A có lý do trong docs/traceability.md); mỗi UC xuất hiện trong docs/traceability.md ánh xạ tới endpoint/màn hình/test. Tự sinh docs/traceability.md dạng bảng BR → mã → test.
Kiểm tra số liệu tài liệu scripts/check_numbers.py: mọi số trong docs/generated/_.md phải sinh từ JSON qua template (Jinja2) — cấm số gõ tay; script so khớp và báo lệch.
Bảo mật: băm mật khẩu argon2; JWT hết hạn + khóa từ .env (không có giá trị mặc định ở môi trường production, app từ chối khởi động nếu thiếu); header an toàn (CSP chặt, X-Content-Type-Options, Referrer-Policy); CORS chặt; giới hạn kích thước body; giới hạn tần suất đăng nhập đơn giản; không log dữ liệu nhạy cảm; test: truy cập không token → 401, token hết hạn, truy cập chéo người dùng, đầu vào quá dài/Unicode lạ, SQL ký tự đặc biệt. Chạy pip-audit (nếu có mạng) và ghi kết quả vào docs/security.md.
Đóng gói: Dockerfile (multi-stage, user không root, healthcheck) + docker-compose.yml (volume cho SQLite, DEMO_MODE bật/tắt); Makefile thêm make all = setup → check → exp-quick → e2e; make demo = seed + run.
Pre-commit (ruff, kiểm tra file lớn, chặn commit data/external/, _.db, .env).
Hiệu năng cơ bản: seed 12 tháng × 200 giao dịch/tháng, các endpoint overview, transactions, forecasts/run < 200 ms trên máy thường (test ngưỡng rộng, không flaky).
Tiêu chí hoàn thành
[ ] Pipeline CI xanh trên nhánh chính (nêu rõ phần nào chưa chạy được cục bộ).
[ ] docs/traceability.md không còn BR/UC "mồ côi".
[ ] make all chạy từ máy sạch.
[ ] docs/security.md liệt kê kiểm tra đã làm và rủi ro còn lại.
Không được làm

Không hạ ngưỡng coverage để CI xanh; không # noqa/type: ignore tràn lan (mỗi chỗ có chú thích lý do).
