# Chương 4. Hiện thực

Ứng dụng sử dụng Python/FastAPI, SQLAlchemy, Alembic, SQLite và frontend HTML/JavaScript ES modules không có bước build. Các phiên bản lấy từ `pyproject.toml`. API xác thực người dùng, lọc dữ liệu theo chủ sở hữu; logic quy tắc thuần đặt trong `app/domain/`. Migration tạo schema và trigger chỉ-thêm-dòng. Mô hình active được nạp từ artifact đã chọn; dự báo lưu snapshot để cảnh báo và đối chiếu không viết lại kết quả lịch sử.

Lệnh thống nhất nằm trong `scripts/tasks.py`; CI định nghĩa kiểm tra tự động. Cách chạy, biến môi trường và giới hạn môi trường được mô tả trong README và `docs/security.md`. Việc Docker chưa chạy thành công phải được giữ đúng trạng thái, không suy ra từ việc file cấu hình tồn tại.
