# P5 — Frontend HTML/JS thuần, tách module, dashboard đẹp và dễ dùng

**Mục tiêu:** thay file HTML 15KB nén chặt bằng ứng dụng nhiều module (ES modules, **không build step, không CDN**), phục vụ bởi FastAPI (`StaticFiles` tại `/`), bao phủ UC01–UC10, có "Phòng thí nghiệm mô hình" nối sản phẩm với nghiên cứu. Tiền đề: P4 xong.

## Cấu trúc
```
web/
  index.html            # 1 thẻ <script type="module" src="js/main.js">, không inline script (CSP-friendly)
  css/ {tokens.css, base.css, components.css, charts.css}
  js/
    main.js router.js (hash routing) store.js (store nhỏ có subscribe) api.js (fetch wrapper, 401→/login, lỗi→toast)
    i18n/vi.js          # TOÀN BỘ chuỗi giao diện
    util/ {format.js (vi-VN, ₫), dom.js (esc, h()), date.js}
    components/ {kpi-card, toast, modal, table, tabs, skeleton, empty-state, badge, field}
    charts/ {cumulative.js, bars.js, gauge.js, reliability.js, axis.js}   # SVG thuần, không thư viện
    views/ {login, dashboard, transactions, limits, categories, alerts, review, close-period, audit, lab, demo-controls}
  tests/*.test.mjs      # node --test
```
Escape mọi dữ liệu động (`esc`/`textContent`); cấm `innerHTML` với chuỗi chưa escape.

## Thiết kế (kế thừa tông teal của nguyên mẫu, nâng chất lượng)
- Token trong `tokens.css`: màu ngữ nghĩa `--accent #0f766e`, `--warn #b45309`, `--danger #b91c1c`, `--ok #15803d`, bề mặt/chữ/viền; **chế độ sáng và tối** (`prefers-color-scheme` + nút chuyển, nhớ bằng `localStorage` có try/catch); thang cỡ chữ, khoảng cách bội 4px, bo góc 12px, bóng nhẹ. Số dùng `font-variant-numeric: tabular-nums`. Font hệ thống có fallback; không phụ thuộc font ngoài.
- Bố cục: thanh điều hướng trái (desktop), thanh tab dưới (mobile ≤ 640px); nội dung tối đa ~1200px; responsive 375/768/1280.
- Trạng thái đầy đủ: skeleton khi tải, empty state có hướng dẫn hành động, lỗi có nút thử lại, toast có `aria-live`.
- Truy cập: tương phản ≥ 4,5:1, focus nhìn thấy, thao tác bằng bàn phím, `prefers-reduced-motion`, mỗi biểu đồ có `role="img"` + `aria-label` + **nút "xem dạng bảng"**.

## Màn hình
1. **Dashboard** (UC05–UC06): 4 KPI (chi lũy kế, % hạn mức đã dùng, dự báo cuối kỳ, **xác suất vượt**); biểu đồ lũy kế so với hạn mức (đường bậc thang theo phiên bản hạn mức), điểm dự báo tại các mốc kèm **dải khoảng 80%**, vùng "tương lai" mờ, cờ cảnh báo; cột phân rã theo nhóm chi; thẻ cảnh báo đang mở có lý do giải thích (đóng góp đặc trưng, nhóm chi chính, độ tin cậy, `data_as_of`) và nút hành động; dải thời gian các mốc.
2. **Giao dịch** (UC02–UC03): form có kiểm tra tức thì, hộp thoại xác nhận nghi trùng, sửa/xóa mềm kèm lý do, lọc/tìm, phân trang.
3. **Hạn mức & nhóm chi** (UC01, UC04): lịch sử phiên bản, cảnh báo BR02 không chặn.
4. **Cảnh báo & quyết định** (UC07): bác bỏ bắt buộc lý do (báo lỗi tại trường), điều chỉnh hạn mức bắt buộc số mới.
5. **Rà soát** (UC08), **Đóng kỳ & đối chiếu** (UC09: hiển thị cả hai định nghĩa "vượt" ở BR18, bảng đúng/sai/bỏ sót, sai số từng dự báo), **Lịch sử & truy vết** (UC10: dòng thời gian).
6. **Phòng thí nghiệm mô hình**: đọc `/api/lab/*` — bảng WAPE theo mốc, chi phí theo k, đường hiệu chuẩn, so kịch bản S0–S3, kết quả Berka (nếu có), kèm **nhãn giả định/giới hạn** bắt buộc. Không tính toán lại số trong trình duyệt.
7. **Điều khiển demo** (chỉ khi `DEMO_MODE`): "Sang ngày kế", "Đến mốc kế", "Đóng kỳ", "Làm lại", nạp dữ liệu demo.

## Kiểm thử
- `node --test web/tests`: `format.js`, `store.js`, thang đo/tick của `axis.js`, hàm dựng đường/bậc thang/dải khoảng (thuần), `esc`.
- **E2E Playwright** (`tests/e2e/`, `make e2e`): đăng ký → tạo kỳ → đặt hạn mức → thêm giao dịch (có ca nghi trùng) → tiến đến ngày 10 → cảnh báo xuất hiện kèm giải thích → bác bỏ không lý do bị chặn → xác nhận + điều chỉnh hạn mức → tiến đến 30 → đóng kỳ → xem đối chiếu và truy vết. Chụp ảnh 375/768/1280 vào `docs/screenshots/` (dùng cho báo cáo).
- Kiểm tra tự động không có lỗi console, không có request ra ngoài origin.

## Tiêu chí hoàn thành
- [ ] `make run` mở được trọn luồng demo bằng chuột và bàn phím.
- [ ] `make e2e` xanh; `node --test` xanh.
- [ ] Không file JS > 300 dòng; không inline script/style handler; không thư viện bên thứ ba.
- [ ] Toàn bộ chuỗi hiển thị nằm trong `i18n/vi.js`.

## Không được làm
Không dùng `localStorage` cho dữ liệu nghiệp vụ (chỉ tùy chọn giao diện). Không giả lập số liệu kết quả ở frontend. Không dùng chart lib/CDN.
