# Backlog P7 revision sau audit

CONFIRM-07=A và CONFIRM-10=A đã được người dùng xác nhận; nguồn Word được rút gọn theo phạm vi đó. Các mục phụ thuộc thông tin còn thiếu trong `TODO_CONFIRMATION.md` tiếp tục chờ bằng chứng. Không sửa nghiệp vụ/model/seed để phục vụ trình bày.

| Ưu tiên | Việc | Đầu vào/phụ thuộc | Tiêu chí nghiệm thu |
|---|---|---|---|
| P0 | Rà trực quan và đối chiếu PDF đề tài cũ đã bổ sung | PDF 20 trang; renderer cần chạy được | Ma trận kế thừa có trang nguồn cho 2 AS-IS, 6/8 cải tiến và Long Thành/BIDV; ảnh xác nhận bố cục/trích dẫn |
| P0 | Rà trực quan PDF hiện tại | CONFIRM-02 hoặc renderer chạy được | Nhật ký từng trang; sửa các trang RTM/từ điển/UC/hình; ảnh kiểm chứng sau sửa |
| P0 | Sửa RTM dùng E2E XML lịch sử | XML quick/e2e, git SHA, môi trường | E2E lần hiện tại ghi Chưa chạy; Pass lịch sử có nhãn nguồn/thời gian/SHA; không mâu thuẫn `test_summary.json` |
| P0 | Chốt cấu trúc 5 chương và giới hạn trang | Mẫu GVHD, CONFIRM-10 | Đề cương được duyệt; nội dung chính 15–25 trang thực tế, phụ lục không tính |
| P0 | Điền thông tin hành chính | CONFIRM-03/04 | Không còn TODO trên bản nộp; tên/mã/tuần/phụ trách được nhóm xác nhận |
| P1 | Viết hai AS-IS và hai TO-BE tương ứng | PDF gốc, BR/UC, CONFIRM-07 | Mỗi luồng có mục đích, đầu vào, quyết định, ngoại lệ và trạng thái hiện thực; không gọi giả thuyết là khảo sát |
| P1 | Gap/Root Cause/ECRS/ma trận giải pháp | Hai luồng đã xác minh | Mỗi kết luận nối vấn đề–giải pháp–BR/UC–bằng chứng; lợi ích chưa đo ghi kỳ vọng |
| P1 | Sửa sơ đồ lớp/ERD, hình và caption | ORM, domain, DOCX | Quan hệ/khóa rõ, không có lớp giả; hình không cắt, chữ đọc được trong PDF |
| P1 | Chỉnh bảng theo loại và phân tích ảnh giao diện | DOCX/PDF hiện tại | RTM/từ điển/UC không xuống dòng từng ký tự; mỗi ảnh có phân tích ngắn; danh mục hình/bảng cập nhật |
| P1 | Cập nhật chương 5 và trích dẫn | artifacts JSON, JUnit đúng lần, nguồn Berka | Số/CI khớp JSON, Berka đúng bản chất tài khoản, nguồn chưa verified không xuất hiện như đã xác minh |
| P2 | RACI/KPI/PDCA đề xuất vận hành | Phạm vi đã duyệt | Có chủ thể và công thức/nguồn đo đề xuất; không ghi thành kết quả đo thật |
| P2 | Biên tập văn phong và cân trang | Bản đã sửa | Giảm đường dẫn trong thân chương, không bảng/hình đứt, không trang trắng bất hợp lý |
| P2 | Kiểm tra cổng môi trường | Chromium/Docker/CI khi sẵn | Log lệnh thật; phần chưa chạy giữ đúng nhãn |

Thứ tự: P0 về nguồn và provenance → P1 về nội dung/thiết kế → P2 biên tập → dựng DOCX/PDF → rà từng trang và số liệu → kiểm tra cuối. Không tự triển khai các bước này trong lượt audit.
