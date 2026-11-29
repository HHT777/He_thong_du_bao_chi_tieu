# Audit báo cáo sau chỉnh sửa

Ngày rà soát: 2026-11-28. Đây là tự đánh giá nội bộ theo rubric mục 15 của `prompts/fix_bao_cao.md`, không phải điểm chính thức của giảng viên. Bản Word và Markdown là bản dựng cần nhóm rà soát; không được xem là bản nộp cuối khi còn mục TODO/chưa xác minh.

## Kết quả tóm tắt

| Hạng mục | Trước sửa (ước lượng nội bộ) | Sau sửa (ước lượng nội bộ) | Cơ sở và giới hạn |
|---|---:|---:|---|
| Bối cảnh, mục tiêu, giá trị (0,75) | 0,45 | 0,62 | Mở đầu nêu mục tiêu, phạm vi và giới hạn; chưa có dữ liệu khảo sát người dùng. |
| Phân tích yêu cầu/nghiệp vụ (1,50) | 0,55 | 1,05 | Chương 1 đã gom nội dung, có AS-IS/TO-BE, tác nhân và NFR; AS-IS chưa được xác minh thực địa. |
| Mô hình hóa (1,50) | 0,75 | 1,08 | Bổ sung nguồn và tách sơ đồ lớp/module; chưa kiểm tra trực quan từng trang Word. |
| Kiến trúc/CSDL (1,25) | 0,80 | 1,02 | Metadata đối chiếu DB: 10 bảng, 86 cột, 6 trigger; sơ đồ ERD và từ điển sinh từ nguồn. |
| Dự báo/hỗ trợ quyết định (1,25) | 0,75 | 1,00 | Nội dung giữ kết quả và quyết định đã khóa, có giới hạn; không tái đánh giá khoa học trong lượt này. |
| Hiện thực/minh chứng (1,00) | 0,50 | 0,76 | Bản Word rút gọn có 7 hình, 8 bảng; Word đo 25 trang. Chưa rà trực quan từng trang. |
| Kiểm thử/đánh giá hệ thống (1,00) | 0,50 | 0,72 | Quick tests 134 passed, 29 deselected; e2e chưa chạy do WinError 5. |
| Thực nghiệm/khoa học (1,00) | 0,60 | 0,78 | Bảng tổng hợp sinh từ artifacts; không đổi số, tham số hay kết luận. |
| Văn phong/bố cục/tài liệu tham khảo (0,75) | 0,40 | 0,57 | Word đo 25 trang, font Times New Roman 13, giãn 1,3; còn 6 nguồn chưa xác minh và chưa rà ảnh từng trang. |
| **Tổng (10,00)** | **5,30** | **7,60** | Tự chấm thận trọng; phần còn chưa kiểm chứng không được tính là đạt hoàn toàn. |

## Kiểm kê và chỉnh sửa

| Nội dung | Nguồn kiểm chứng | Vấn đề và xử lý | Trạng thái |
|---|---|---|---|
| Mở đầu/Chương 1 | `docs/report/sections/mo_dau.md`, `chuong_1.md`, BR/UC | Viết lại mục tiêu, phạm vi; gộp phần trùng; mô tả AS-IS là giả thuyết và phân biệt lợi ích kỳ vọng. | Đã sửa; nội dung đã đọc lại |
| Chương 2–3 và sơ đồ | `docs/report/diagrams/*.puml`, `diagram_trace.md`, `code_inventory.md` | Sửa use case, DFD ngữ cảnh, BPMN; tách class/module; trace có 253 phần tử. | Test truy vết pass; chưa rà trang Word |
| Kết quả | `artifacts/results/*.json`, `NUMBERS.json` | Bảng E4 và biểu đồ sinh từ JSON; alias WAPE/chi phí được render trong cả hai định dạng. | Kiểm tra nội dung DOCX: không còn token số thô |
| Kiểm thử | JUnit XML và `test_summary.json` | Quick: 134 passed, 29 deselected; báo cáo UC đánh dấu trạng thái lấy từ XML. | E2E chưa chạy; không tính Pass |
| CSDL/từ điển | ORM, migration, SQLite tạm | Schema khớp 10 bảng, 86 cột, 6 trigger; 0 cột thiếu diễn giải. | Đã xác minh bằng script |
| Tài liệu tham khảo | `docs/report/references.yaml` | Chỉ 8 nguồn verified được xuất vào danh mục; các nguồn còn lại giữ ngoài danh mục chính thức. | Cần nhóm xác minh nguồn còn lại |

## Việc chưa xác minh / xử lý tiếp

- E2E không chạy: Playwright không khởi chạy được Node executable trong sandbox Windows (`WinError 5`). Chạy lại trên máy có Chromium hoạt động.
- Word COM đã mở bản DOCX rút gọn ở chế độ chỉ đọc, `Repaginate()` và `ComputeStatistics(2)` trả 25 trang. Chưa xuất/rà PDF mới theo từng trang; PDF cũ 63 trang trong thư mục không đại diện cho DOCX mới. Cần kiểm tra mục lục/danh mục trường, caption cùng trang và độ đọc hình trước khi nộp.
- 8 placeholder metadata trong bản DOCX còn phải được nhóm điền; không tự điền tên sinh viên/giảng viên/lớp.
- 6 tài liệu tham khảo còn `verified: false`; cần xác minh bibliographic metadata trước khi đưa vào danh mục chính thức.
- Chưa xác nhận các hạng mục vận hành ngoài phạm vi máy hiện tại như Docker daemon, pip-audit, CI runner và nhiều worker.
- Bản DOCX được lưu tại `docs/report/Bao_cao_tieu_luan.docx`; chưa đổi tên thành `Bao_cao_tieu_luan_Final.docx` vì chưa qua rà soát trực quan và chưa phải bản nộp cuối.
