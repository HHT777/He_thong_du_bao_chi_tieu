# Chương 3. Thiết kế và giải pháp

## 3.1 Kiến trúc và mô hình quyết định

Web gọi FastAPI router; router chuyển xử lý cho service; quy tắc thuần đặt trong `app/domain/`; SQLAlchemy lưu dữ liệu SQLite. Lõi khoa học `src/ngansach/` dùng để tạo đặc trưng, huấn luyện/đánh giá và dự báo. Mô hình active là LR; chính sách cảnh báo sản phẩm là theta theo các quyết định đã khóa. Xác suất vượt được trình bày như thông tin tham khảo, không thay thế chính sách active.

## 3.2 Giao diện và dữ liệu

Giao diện gồm tổng quan, giao dịch, cảnh báo, đóng kỳ/đối chiếu, truy vết và Lab. Ảnh minh họa gốc ở `docs/screenshots/`. ERD được sinh từ metadata SQLAlchemy; từ điển 10 bảng và mô tả cột ở `docs/report/generated/data_dictionary.md` và `docs/report/column_descriptions.yaml`.

## 3.3 Vận hành, chuyển giao và tích hợp

Vận hành tháng: mở kỳ → nhập giao dịch → chạy dự báo ở mốc → xem cảnh báo/ra quyết định → đóng kỳ → đối chiếu → truy vết. RACI tối thiểu: chủ ngân sách chịu trách nhiệm nhập liệu và quyết định; hệ thống thực hiện kiểm tra, tính dự báo và lưu dấu vết; vai trò triển khai/bảo trì cần được phân công khi bàn giao.

KPI có thể tính từ log/đối chiếu gồm tỷ lệ kỳ có dữ liệu đầy đủ, tỷ lệ forecast được tạo đúng mốc, số báo sai/bỏ sót và độ trễ xử lý; giá trị KPI trên dữ liệu mô phỏng phải gắn nhãn mô phỏng. Giám sát/log nên theo dõi lỗi API, tình trạng migration, độ trễ và lỗi sinh dự báo, không ghi mật khẩu/token. REST API và mô hình dự báo là tích hợp hiện thực; nhập CSV hoặc kết nối ngân hàng/ví là **đề xuất (chưa hiện thực)**.

Chuyển giao gồm README, `tasks.py`, `docs/api.md`, quyết định, quy trình migration và kiểm kê giới hạn. Docker đã có cấu hình nhưng build/run chưa được xác nhận thực tế trong môi trường phát triển. Cơ chế cô lập người dùng và trigger bất biến đã có; các nghĩa vụ pháp lý cụ thể chưa được đánh giá.
