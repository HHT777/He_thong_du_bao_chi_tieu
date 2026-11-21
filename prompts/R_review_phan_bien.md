# R — Prompt rà soát (dùng lại sau MỖI phase P0–P7)

Hãy đóng vai **người phản biện khó tính**, không phải tác giả. Không sửa gì trong lượt này; chỉ xuất báo cáo `docs/audit/REVIEW_<phase>.md`.

1. Chạy `make check` (và `make e2e`/`make exp-quick` nếu liên quan). Ghi kết quả thật.
2. Đối chiếu từng mục "Tiêu chí hoàn thành" của prompt phase vừa làm: ✔/✘ + bằng chứng (lệnh, đường dẫn file).
3. Săn lỗi theo danh mục: **rò rỉ tương lai** (BR06); dùng tập kiểm tra để chọn tham số; seed/cấu hình bị chọn lọc; số liệu gõ tay không có nguồn JSON; khẳng định vượt quá bằng chứng (so với khoảng tin cậy); logic nghiệp vụ nằm trong router; float cho tiền; UPDATE/DELETE trên bảng chỉ-thêm-dòng; truy cập chéo người dùng; chuỗi UI ngoài `i18n/vi.js`; tham số "Đề xuất/Cần chốt" bị hard-code; test chỉ kiểm tra đường vui; `noqa`/`type: ignore` thiếu lý do.
4. Chọn ngẫu nhiên 5 con số trong tài liệu/UI và truy ngược về JSON gốc; báo cáo kết quả.
5. Xếp hạng vấn đề: **Chặn** / Nên sửa / Gợi ý, mỗi mục có vị trí file:dòng và cách sửa đề xuất.
