P5 — Frontend (bản đã gắn bối cảnh và chia chặng)

Cách dùng: Codex đọc AGENTS.md và file này, chỉ làm đúng chặng được giao (A, B hoặc C), dừng ở ranh giới sạch, KHÔNG tự sang chặng sau.

Bối cảnh đã chốt (từ P0–P4)
Backend FastAPI đã xong và đã merge (tag p4-backend): API tiền tố /api, xác thực JWT, 32 route (34 khi DEMO_MODE=true). Hợp đồng API là docs/api.md và OpenAPI (/openapi.json) — đọc chúng, không đoán đường dẫn hay tên trường.
Frontend được phục vụ bởi chính FastAPI (StaticFiles mount tại /, đăng ký SAU các route /api để không che chúng). Không thêm backend mới; nếu phát hiện lỗi/thiếu ở API, ghi vào docs/decisions/ (số tiếp theo còn trống) và sửa tối thiểu kèm test, không đổi hành vi đã khóa.
Mô hình active = Linear Regression; chính sách cảnh báo mặc định theta. p_exceed chỉ là thông tin tham khảo, luôn kèm nhãn "ước lượng hiệu chuẩn trên dữ liệu mô phỏng". Hiển thị forecast.limitations[] cho người dùng ở thẻ dự báo.
Kết quả nghiên cứu cho trang "Phòng thí nghiệm mô hình" lấy từ /api/lab/results và /api/lab/model; không tính lại số trong trình duyệt. Phải hiển thị nhãn giả định: dữ liệu mô phỏng, kịch bản S1–S3 là giả định của đề tài; dữ liệu Berka là dòng tiền ra tài khoản ngân hàng, không phải chi tiêu hộ gia đình; trên Berka mô hình cây tốt hơn LR còn mô hình active vẫn là LR (quyết định 012).
Dữ liệu demo: yêu cầu kỳ hiện tại của người dùng demo có cảnh báo xuất hiện ổn định ở mốc 15 hoặc 20 để buổi demo luôn có cảnh báo. Nếu seed hiện tại không đảm bảo (hiện chỉ 1 cảnh báo trong 7 kỳ), điều chỉnh demo/seed bằng cách chọn kỳ có tổng chi vượt hạn mức từ dữ liệu mô phỏng sẵn có (seed cố định, không đổi mô hình/ngưỡng), kèm test.
Môi trường: Windows; không cài gói qua mạng. Không có thư viện frontend, không CDN, không build step. Playwright cần playwright install chromium (cần mạng): nếu không chạy được trong sandbox, vẫn viết test e2e, đánh dấu e2e, và báo rõ "chưa chạy"; người dùng sẽ cài và chạy tay.
Chuỗi giao diện chỉ nằm trong web/js/i18n/vi.js. Không inline script/style handler. Mọi dữ liệu động phải được escape.
Phân chặng (mỗi chặng commit riêng; python scripts/tasks.py check và node --test web/tests xanh mới được báo xong)

Chặng A — Nền và dashboard: cấu trúc web/, tokens sáng/tối, base/components CSS, router.js (hash), store.js, api.js (401 -> đăng nhập, lỗi -> toast, có Authorization), i18n/vi.js, util/\*, component dùng chung (kpi-card, toast, modal, table, tabs, skeleton, empty-state, badge, field), màn hình đăng nhập/đăng ký và Dashboard (4 KPI, biểu đồ lũy kế + hạn mức bậc thang + dải khoảng 80% + vùng tương lai + cờ cảnh báo, phân rã theo nhóm, thẻ cảnh báo mở có giải thích), mount StaticFiles, test node --test cho các hàm thuần (format, store, axis/scale, dựng đường/bậc thang/dải, esc).
Chặng B — Nghiệp vụ: màn Giao dịch (form, nghi trùng + xác nhận, sửa/xóa mềm kèm lý do, lọc/tìm/phân trang), Hạn mức & nhóm chi (lịch sử phiên bản, cảnh báo BR02), Cảnh báo & quyết định (bác bỏ bắt buộc lý do; điều chỉnh hạn mức bắt buộc số mới), Rà soát, Đóng kỳ & đối chiếu (hiển thị cả hai định nghĩa "vượt" BR18), Lịch sử & truy vết.
Chặng C — Lab, demo, hoàn thiện: Phòng thí nghiệm mô hình (với nhãn giả định bắt buộc), điều khiển demo (chỉ khi DEMO_MODE), responsive 375/768/1280, trạng thái đầy đủ (skeleton/empty/lỗi), truy cập (tương phản, focus, bàn phím, prefers-reduced-motion, nút "xem dạng bảng" cho biểu đồ), E2E Playwright + ảnh chụp vào docs/screenshots/, kiểm tra không lỗi console và không request ra ngoài origin.

Báo cáo cuối mỗi chặng (≤ 25 dòng): lệnh thật đã chạy + kết quả; số file JS và dòng lớn nhất (mục tiêu ≤ 300 dòng/file); chuỗi UI nào còn nằm ngoài i18n/vi.js (nên bằng 0); việc chưa chạy được (ví dụ Playwright) và lý do; rủi ro; điều kiện sang chặng sau.

Đặc tả chi tiết (áp dụng cho cả ba chặng)

Mục tiêu: thay file HTML 15KB nén chặt bằng ứng dụng nhiều module (ES modules, không build step, không CDN), phục vụ bởi FastAPI (StaticFiles tại /), bao phủ UC01–UC10, có "Phòng thí nghiệm mô hình" nối sản phẩm với nghiên cứu. Tiền đề: P4 xong.

Cấu trúc
web/
index.html # 1 thẻ <script type="module" src="js/main.js">, không inline script (CSP-friendly)
css/ {tokens.css, base.css, components.css, charts.css}
js/
main.js router.js (hash routing) store.js (store nhỏ có subscribe) api.js (fetch wrapper, 401→/login, lỗi→toast)
i18n/vi.js # TOÀN BỘ chuỗi giao diện
util/ {format.js (vi-VN, ₫), dom.js (esc, h()), date.js}
components/ {kpi-card, toast, modal, table, tabs, skeleton, empty-state, badge, field}
charts/ {cumulative.js, bars.js, gauge.js, reliability.js, axis.js} # SVG thuần, không thư viện
views/ {login, dashboard, transactions, limits, categories, alerts, review, close-period, audit, lab, demo-controls}
tests/\*.test.mjs # node --test

Escape mọi dữ liệu động (esc/textContent); cấm innerHTML với chuỗi chưa escape.

Thiết kế (kế thừa tông teal của nguyên mẫu, nâng chất lượng)
Token trong tokens.css: màu ngữ nghĩa --accent #0f766e, --warn #b45309, --danger #b91c1c, --ok #15803d, bề mặt/chữ/viền; chế độ sáng và tối (prefers-color-scheme + nút chuyển, nhớ bằng localStorage có try/catch); thang cỡ chữ, khoảng cách bội 4px, bo góc 12px, bóng nhẹ. Số dùng font-variant-numeric: tabular-nums. Font hệ thống có fallback; không phụ thuộc font ngoài.
Bố cục: thanh điều hướng trái (desktop), thanh tab dưới (mobile ≤ 640px); nội dung tối đa ~1200px; responsive 375/768/1280.
Trạng thái đầy đủ: skeleton khi tải, empty state có hướng dẫn hành động, lỗi có nút thử lại, toast có aria-live.
Truy cập: tương phản ≥ 4,5:1, focus nhìn thấy, thao tác bằng bàn phím, prefers-reduced-motion, mỗi biểu đồ có role="img" + aria-label + nút "xem dạng bảng".
Màn hình
Dashboard (UC05–UC06): 4 KPI (chi lũy kế, % hạn mức đã dùng, dự báo cuối kỳ, xác suất vượt); biểu đồ lũy kế so với hạn mức (đường bậc thang theo phiên bản hạn mức), điểm dự báo tại các mốc kèm dải khoảng 80%, vùng "tương lai" mờ, cờ cảnh báo; cột phân rã theo nhóm chi; thẻ cảnh báo đang mở có lý do giải thích (đóng góp đặc trưng, nhóm chi chính, độ tin cậy, data_as_of) và nút hành động; dải thời gian các mốc.
Giao dịch (UC02–UC03): form có kiểm tra tức thì, hộp thoại xác nhận nghi trùng, sửa/xóa mềm kèm lý do, lọc/tìm, phân trang.
Hạn mức & nhóm chi (UC01, UC04): lịch sử phiên bản, cảnh báo BR02 không chặn.
Cảnh báo & quyết định (UC07): bác bỏ bắt buộc lý do (báo lỗi tại trường), điều chỉnh hạn mức bắt buộc số mới.
Rà soát (UC08), Đóng kỳ & đối chiếu (UC09: hiển thị cả hai định nghĩa "vượt" ở BR18, bảng đúng/sai/bỏ sót, sai số từng dự báo), Lịch sử & truy vết (UC10: dòng thời gian).
Phòng thí nghiệm mô hình: đọc /api/lab/\* — bảng WAPE theo mốc, chi phí theo k, đường hiệu chuẩn, so kịch bản S0–S3, kết quả Berka (nếu có), kèm nhãn giả định/giới hạn bắt buộc. Không tính toán lại số trong trình duyệt.
Điều khiển demo (chỉ khi DEMO_MODE): "Sang ngày kế", "Đến mốc kế", "Đóng kỳ", "Làm lại", nạp dữ liệu demo.
Kiểm thử
node --test web/tests: format.js, store.js, thang đo/tick của axis.js, hàm dựng đường/bậc thang/dải khoảng (thuần), esc.
E2E Playwright (tests/e2e/, make e2e): đăng ký → tạo kỳ → đặt hạn mức → thêm giao dịch (có ca nghi trùng) → tiến đến ngày 10 → cảnh báo xuất hiện kèm giải thích → bác bỏ không lý do bị chặn → xác nhận + điều chỉnh hạn mức → tiến đến 30 → đóng kỳ → xem đối chiếu và truy vết. Chụp ảnh 375/768/1280 vào docs/screenshots/ (dùng cho báo cáo).
Kiểm tra tự động không có lỗi console, không có request ra ngoài origin.
Tiêu chí hoàn thành
[ ] make run mở được trọn luồng demo bằng chuột và bàn phím.
[ ] make e2e xanh; node --test xanh.
[ ] Không file JS > 300 dòng; không inline script/style handler; không thư viện bên thứ ba.
[ ] Toàn bộ chuỗi hiển thị nằm trong i18n/vi.js.
Không được làm

Không dùng localStorage cho dữ liệu nghiệp vụ (chỉ tùy chọn giao diện). Không giả lập số liệu kết quả ở frontend. Không dùng chart lib/CDN.
