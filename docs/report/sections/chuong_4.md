# Chương 4. Hiện thực

Ứng dụng sử dụng Python/FastAPI, SQLAlchemy, Alembic, SQLite và frontend HTML/JavaScript ES modules không có bước build. Các phiên bản lấy từ `pyproject.toml`. API xác thực người dùng, lọc dữ liệu theo chủ sở hữu; logic quy tắc thuần đặt trong `app/domain/`. Migration tạo schema và trigger chỉ-thêm-dòng. Mô hình active được nạp từ artifact đã chọn; dự báo lưu snapshot để cảnh báo và đối chiếu không viết lại kết quả lịch sử.

Lệnh thống nhất nằm trong `scripts/tasks.py`; CI định nghĩa kiểm tra tự động. Cách chạy, biến môi trường và giới hạn môi trường được mô tả trong README và `docs/security.md`. Việc Docker chưa chạy thành công phải được giữ đúng trạng thái, không suy ra từ việc file cấu hình tồn tại.

## 4.1 Công nghệ và tổ chức mã

Backend dùng Python, FastAPI, SQLAlchemy và SQLite; migration được điều khiển qua Alembic. Frontend là HTML và JavaScript ES modules thuần, không cần bước build. Phần mô hình dùng thư viện khoa học được khai báo ở `pyproject.toml`; môi trường phải theo cấu hình dự án để so sánh thực nghiệm có thể tái lập. Phiên bản thực tế được xác nhận từ venv, không lấy từ trí nhớ hoặc tài liệu thứ cấp.

Mã chia theo trách nhiệm. `app/routers/` khai báo HTTP và xác thực; `app/services/` điều phối nghiệp vụ và truy vấn; `app/domain/` giữ tính toán và quy tắc thuần; `app/schemas/` định nghĩa hợp đồng request/response; `app/db/` giữ model và session. `src/ngansach/` là lõi nghiên cứu dùng lại đặc trưng, mô hình và chấm điểm. Kiểm kê AST ở `docs/report/code_inventory.md` là chỉ mục tên thật; thành phần không có docstring được đánh dấu rõ.

## 4.2 Cài đặt và khởi động

Trong PowerShell, người dùng tạo môi trường ảo, kích hoạt rồi gọi setup. Lệnh run qua `tasks.py` migrate DB cấu hình trước khi chạy Uvicorn. Khi DB chưa ở revision head nếu bỏ qua đường run, ứng dụng từ chối phục vụ và hướng dẫn nâng cấp schema. Cách này làm rõ trách nhiệm schema và tránh lỗi thiếu bảng xuất hiện muộn ở lần đăng ký đầu tiên.

Đối với demo, đặt `DEMO_MODE=true` trong phiên PowerShell, sau đó chạy `scripts/tasks.py demo` và dùng nút đăng nhập demo trên trang. Không dùng tài khoản hay dữ liệu thô cá nhân cho màn trình bày. Test trình duyệt cần Chromium Playwright sẵn; build báo cáo ghi trạng thái thăm dò trình duyệt thay vì tính test chưa chạy thành Pass.

## 4.3 Tự động hóa chất lượng và cấu hình

`scripts/tasks.py` là điểm vào cho lint, test nhanh, check, run, thực nghiệm, e2e và tạo báo cáo. `check` kết hợp Ruff, pytest nhanh, truy vết BR/UC và checksum legacy. `report` tái tạo bảng số, sơ đồ nếu công cụ sẵn, báo cáo test, Word nháp, slide và kiểm tra số trôi. Các lệnh độc lập vẫn gọi được để chẩn đoán từng bước.

Thông tin bí mật lấy từ môi trường; `.env` là tệp cục bộ và bị loại khỏi kiểm soát phiên bản. DEMO_MODE là cờ cho route và điều khiển demo. Cấu hình mốc, θ, chính sách và giới hạn huấn luyện có tên thay vì rải số trong mã. Thay đổi giá trị đã khóa cần quyết định mới và thực nghiệm mới, không chỉnh theo đầu ra thuận tiện.

## 4.4 Giới hạn hiện thực

Ứng dụng dùng SQLite và bộ đếm đăng nhập trong bộ nhớ tiến trình. Vì vậy chưa thể suy ra khả năng hoạt động nhiều instance, đồng bộ bộ đếm hay chịu lỗi cao. Dockerfile/Compose có cấu hình nhưng build và healthcheck chỉ được xác nhận khi thực sự chạy được daemon. Hướng dẫn giữ trạng thái chưa xác nhận này thay vì mô tả như kiểm thử thành công.
