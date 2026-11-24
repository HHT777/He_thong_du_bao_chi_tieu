P4 — Backend thật (bản đã gắn bối cảnh và chia chặng)

Cách dùng: Codex đọc AGENTS.md và file này, chỉ làm đúng chặng được giao (A, B hoặc C), dừng ở ranh giới sạch, KHÔNG tự sang chặng sau.

Bối cảnh đã chốt (từ P0–P3)
P2 đã đóng và merge vào master (tag p2-research). Mô hình active = Linear Regression (artifacts/models/active.json), khoảng dự báo conformal chuẩn hóa.
Chính sách cảnh báo mặc định ALERT_POLICY=theta (quyết định 006). p_exceed vẫn tính và hiển thị như thông tin tham khảo, kèm nhãn "ước lượng hiệu chuẩn trên dữ liệu mô phỏng".
Đọc known_limitations trong active.json và đưa vào API dưới dạng forecast.limitations[].
Môi trường: Windows; sandbox chặn tiến trình song song; không cần mạng; không cài gói qua mạng. Dùng đường dẫn tương đối, UTF-8 tường minh, script bằng Python (không curl/bash).
Số quyết định mới: dùng số tiếp theo còn trống trong docs/decisions/, không sửa quyết định cũ.
Phân chặng (mỗi chặng commit riêng; python scripts/tasks.py check xanh mới được báo xong)

Chặng A — Nền dữ liệu và nghiệp vụ thuần

Kiểm tra active.joblib có nằm trong git hay bị .gitignore chặn. Nếu bị chặn: thêm ngoại lệ có chú thích (file nhỏ) HOẶC thêm lệnh tasks.py train-active tái sinh từ cấu hình cố định; ghi quyết định.
Khóa trước (commit riêng trước khi viết mã): các tham số "Đề xuất/Cần chốt" thành cấu hình có mặc định và nguồn gốc: mốc 10/15/20/25; θ; biên phát lại 5%; ngưỡng rà soát 3×trung vị (≥3 mẫu) và 30% hạn mức; EXCEED*DEFINITION (mặc định limit_at_close, luôn tính cả hai); ALERT_POLICY=theta; quy ước tháng n ngày (ngoại suy dùng n, ghi giới hạn mô hình huấn luyện trên tháng 30 ngày).
app/db: models đúng ERD 10 thực thể (tiền INTEGER đồng; CHECK/UNIQUE/FK/chỉ mục) + migration Alembic đầu tiên gồm trigger SQLite chặn UPDATE/DELETE trên budget_limit, transaction_revision, decision.
app/domain (hàm thuần, không import FastAPI/SQLAlchemy; mã BR trong docstring): rules (BR01–BR08, BR16), forecasting (as-of d: txn_date ≤ d VÀ entered_day ≤ d; fallback khi <3 tháng lịch sử, confidence thấp), alerts (BR11–BR15), reconciliation (UC09, cả hai định nghĩa BR18).
Test: mỗi BR một test test_brNN*...; hypothesis cho không rò rỉ (thêm giao dịch có entered_day > d không đổi dự báo tại d); test trigger (UPDATE/DELETE phải lỗi thật từ SQLite); Alembic upgrade/downgrade/upgrade; chuyển các ca logic thuần của legacy/kiem_thu_nguyen_mau.js.
Mục tiêu độ phủ app/domain ≥ 90%.

Chặng B — Dịch vụ và API services/, routers/, auth (argon2 + JWT hết hạn), clock/chế độ demo, demo/seed và demo/advance, lab/\* đọc artifacts/. Test API: cô lập người dùng ở mọi endpoint (404 khi truy cập chéo), không rò rỉ, 16 test chuyển từ JS, hợp đồng forecast_service với mô hình thật và mô hình giả. Router không chứa logic nghiệp vụ.

Chặng C — Hoàn thiện scripts/demo_flow.py (Python + httpx) chạy trọn luồng; độ phủ app ≥ 85%; alembic upgrade head trên DB trống; dọn dẹp, tài liệu docs/api.md.

Báo cáo cuối mỗi chặng (≤ 30 dòng): lệnh thật đã chạy + kết quả; độ phủ; BR nào đã có test và BR nào chưa (lý do); quyết định đã khóa; rủi ro; điều kiện sang chặng sau.

Đặc tả chi tiết (áp dụng cho cả ba chặng)

Mục tiêu: thay nguyên mẫu localStorage bằng hệ thống có CSDL, xác thực, cô lập dữ liệu, truy vết, và dự báo thật từ mô hình đã chọn ở P2. Tiền đề: P0–P2 xong (artifacts/models/active.joblib, ngansach.forecast_service).

Đọc trước

AGENTS.md, docs/rules/{BR,UC,ERD}.md, legacy/nguyen-mau-ngan-sach.html (đọc logic: runFc, decide, closeP, addTx, gen), legacy test JS (16 kiểm thử là đặc tả hành vi tối thiểu cần giữ lại), src/ngansach/forecast_service.py.

Kiến trúc
app/
main.py config.py deps.py security.py (argon2 + JWT, hết hạn) clock.py
db/ {base.py, models.py, session.py} # SQLAlchemy 2.0; Alembic: migrations/
domain/ {rules.py, alerts.py, forecasting.py, reconciliation.py} # HÀM THUẦN, không import FastAPI/SQLAlchemy
services/ {period_service, limit_service, tx_service, forecast_service, alert_service, close_service, audit_service}
routers/ {auth, periods, limits, categories, transactions, forecasts, alerts, close, audit, lab, demo, health}
schemas/ (Pydantic v2) errors.py (mã lỗi + thông điệp tiếng Việt)
alembic.ini migrations/

Thực thể (đúng ERD): user, budget_period, category, budget_limit (chỉ thêm), transaction, transaction_revision (chỉ thêm), forecast, alert, decision (chỉ thêm), period_reconciliation. Tiền là INTEGER đồng. Ràng buộc: CHECK(amount>0), FK, UNIQUE (user_id, year, month), chỉ mục theo (period_id, txn_date). Trigger SQLite chặn UPDATE/DELETE trên 3 bảng chỉ-thêm (migration Alembic), có test xác nhận.

Hành vi nghiệp vụ (hàm thuần trong domain/, mã BR trong docstring)
BR01–BR04: kỳ = tháng dương lịch/người dùng; hạn mức tổng bắt buộc, hạn mức nhóm tùy chọn; tổng nhóm > tổng ⇒ trả warnings[], không chặn; mỗi lần sửa tạo phiên bản mới; cảnh báo lưu limit_version_id.
BR05–BR06: kiểm tra số tiền > 0, ngày không ở tương lai (theo Clock); lưu riêng txn_date và entered_at; lũy kế/dự báo "as-of d" chỉ dùng giao dịch có txn_date ≤ d và entered_day ≤ d.
BR07, BR17: sửa/xóa = tạo transaction_revision (xóa mềm) + tính lại lũy kế; cảnh báo cũ không bị viết lại; sau khi đóng kỳ vẫn sửa được nhưng bắt buộc reason.
BR08: nghi trùng (cùng ngày, số tiền, nhóm) ⇒ phản hồi 409/needs_confirmation kèm giao dịch bị trùng; chỉ ghi khi force=true.
BR09–BR10: mốc cấu hình theo kỳ (mặc định 10/15/20/25). Đủ ≥3 tháng lịch sử ⇒ dùng mô hình active; thiếu ⇒ dùng typical_ratio/ngoại suy, gắn confidence="thấp" và nêu dữ liệu thiếu. Tháng có n ngày: ngoại suy dùng n thay cho 30; ghi giới hạn này vào docs/decisions/ (mô hình huấn luyện trên tháng 30 ngày).
BR11–BR13: cảnh báo khi forecast ≥ θ×limit hoặc p_exceed ≥ p\* (chính sách chọn bằng cấu hình ALERT_POLICY=theta|probability); tối đa 1 cảnh báo mở/kỳ; phát lại chỉ khi dự báo tăng ≥ 5%, hạn mức đổi, hoặc cảnh báo cũ đã xử lý (tham số cấu hình, đánh dấu "Cần chốt"). Nội dung cảnh báo (BR12): dự báo, khoảng 80%, p_exceed, hạn mức + phiên bản, chênh lệch, nhóm chi đóng góp lớn nhất, phương pháp, data_as_of, contributions giải thích.
BR14–BR15: quyết định xác nhận/bác bỏ/hoãn + hành động hoãn chi/điều chỉnh hạn mức/giữ nguyên; bác bỏ bắt buộc lý do; điều chỉnh hạn mức bắt buộc hạn mức mới > 0 và tạo phiên bản mới; bác bỏ không xóa cảnh báo.
BR16: giao dịch > 3×trung vị cùng nhóm (cần ≥3 mẫu) hoặc > 30% hạn mức tổng ⇒ vào danh sách rà soát (gợi ý, không chặn).
BR18: cấu hình EXCEED_DEFINITION = limit_at_close | limit_at_alert; tính cả hai trong đối chiếu và hiển thị cả hai, mặc định limit_at_close.
BR19: lọc user_id ở tầng service; truy cập chéo ⇒ 404.
Đối chiếu (UC09): tổng chi thực tế, cờ vượt, ngày vượt đầu tiên, từng dự báo (sai số), từng cảnh báo (đúng sớm k ngày / báo sai / sau ngày vượt), bỏ sót, độ sớm.
Clock: sản xuất dùng ngày thực; chế độ demo lưu simulated_today theo kỳ; POST /api/demo/advance {days|to_mark} tự chạy dự báo tại mọi mốc đi qua. POST /api/demo/seed tạo người dùng demo với 6 tháng lịch sử sinh từ generate_with_daily (chia chi theo nhóm với trọng số 0,38/0,20/0,14/0,12/0,06/0,10 + nhiễu, 1–3 giao dịch/ngày, entered_at = ngày giao dịch hoặc trễ ngẫu nhiên 0–2 ngày).
API (tiền tố /api, OpenAPI đầy đủ, lỗi có code + message tiếng Việt)

POST auth/register|login, GET me · POST/GET periods, GET periods/{id}/overview · POST periods/{id}/limits, GET …/limits · CRUD categories (lưu trữ thay vì xóa) · POST/GET periods/{id}/transactions, PATCH/DELETE transactions/{id} (kèm reason), GET periods/{id}/review, POST transactions/{id}/review · POST periods/{id}/forecasts/run, GET …/forecasts (idempotent theo kỳ+mốc+phiên bản hạn mức+data_as_of) · GET alerts, POST alerts/{id}/decision · POST periods/{id}/close, GET …/reconciliation · GET periods/{id}/audit (UC10: gộp phiên bản hạn mức, revision giao dịch, quyết định theo thời gian) · GET lab/results, GET lab/model (đọc artifacts/) · demo/\* (chỉ bật khi DEMO_MODE=true) · GET health.

Kiểm thử (pytest + httpx, SQLite in-memory mỗi test)
Chuyển 16 kiểm thử logic của kiem*thu_nguyen_mau.js thành test pytest (cùng ý nghĩa): từ chối số tiền ≤ 0 và ngày tương lai; nghi trùng + force; dự báo = lũy kế/d×30 trong chế độ fallback; tối đa 1 cảnh báo mở; bác bỏ cần lý do; điều chỉnh hạn mức tạo v2; đối chiếu khớp tổng; khóa/yêu cầu lý do sau đóng kỳ; v.v.
Test mỗi BR theo quy ước tên test_brNN*….
Không rò rỉ: thêm giao dịch có entered_day > d không làm đổi dự báo tại mốc d (kiểm tra thuộc tính với hypothesis).
Trigger chỉ-thêm-dòng: UPDATE/DELETE trên 3 bảng phải lỗi.
Cô lập người dùng: user B không đọc/ghi được dữ liệu user A (404) ở mọi endpoint.
Hợp đồng forecast_service với mô hình thật và với mô hình giả (mock).
Tiêu chí hoàn thành
[ ] make run khởi động; /docs hiển thị OpenAPI; POST /api/demo/seed rồi chạy trọn luồng bằng curl/script scripts/demo_flow.sh.
[ ] make check xanh; độ phủ app/domain ≥ 90%, toàn app ≥ 85%.
[ ] Alembic: alembic upgrade head trên DB trống thành công; downgrade/upgrade lặp lại được.
[ ] Không còn logic nghiệp vụ trong router (router chỉ phân tích/trả về).
Không được làm

Không lưu mật khẩu thô; không để lộ stack trace; không dùng float cho tiền; không hard-code θ/mốc/biên 5%/ngưỡng 3×/30%.
