# Bảo mật và giới hạn đã biết

## Đã kiểm tra

- Mật khẩu lưu dưới dạng Argon2id; JWT có hạn dùng, chữ ký và issuer. Production yêu cầu `JWT_SECRET` từ biến môi trường hoặc `.env`; file `.env` không được commit hoặc sao chép vào image.
- Dữ liệu người dùng được lọc theo chủ sở hữu; truy cập chéo trả `404`. Ba bảng chỉ-thêm-dòng được bảo vệ bởi service và trigger SQLite. Body quá lớn bị từ chối.
- API trả lỗi có `code` và thông báo chung; lỗi cơ sở dữ liệu không ghi tham số SQL hoặc mật khẩu vào log. Email có ký tự điều khiển/ẩn và đầu vào quá dài bị từ chối; chuỗi giống SQL không vượt qua truy vấn tham số hóa.
- CSP không cho script/style inline hoặc `eval`, CORS mặc định không cho origin khác, thêm header chống dò MIME và không gửi referrer. Production không công bố `/docs`, `/redoc`, `/openapi.json`.
- Đăng nhập bị giới hạn theo IP kết nối và cửa sổ thời gian; test xác nhận lỗi `429` và thông báo tiếng Việt. Thao tác demo seed/reset lặp qua trình duyệt không bị giới hạn đăng nhập chặn; production vẫn giữ cấu hình đã khóa.
- Dockerfile và Compose đã được kiểm tra tĩnh: image hai giai đoạn, user không root, healthcheck, volume SQLite và lệnh `run` migrate bằng Alembic trước Uvicorn. `.dockerignore` loại dữ liệu thô, DB, `.env`, Git và venv; Dockerfile chỉ sao chép mô hình và JSON cần cho UI.

## Chưa chạy / chưa xác nhận

- `pip-audit`: **chưa chạy** vì gói chưa cài và sandbox không cho cài qua mạng. Chưa xác nhận tình trạng lỗ hổng của các phiên bản phụ thuộc.
- Build, khởi động và healthcheck Docker: **chưa chạy** vì Docker daemon không kết nối được. `docker compose config --quiet` chỉ xác nhận cú pháp/cấu hình Compose; `hadolint` không có sẵn.
- Job GitHub Actions và thử `clean-check` từ checkout sạch: chưa xác nhận trên runner. Trong sandbox, cài phụ thuộc offline dừng ở `setuptools>=68` do cache không có wheel.
- `all` chưa chạy trọn vẹn cục bộ vì bước `setup` cần nguồn gói pip; thứ tự và dừng ở lỗi đầu đã có test không truy cập mạng.

## Rủi ro còn lại

- Bộ đếm đăng nhập chỉ nằm trong bộ nhớ một tiến trình. Nhiều worker/instance có bộ đếm riêng; người dùng chung IP có thể ảnh hưởng nhau. Trước khi triển khai nhiều instance cần bộ đếm dùng chung và chính sách proxy đáng tin.
- `DEMO_MODE=true` cho phép tạo bản demo qua endpoint seed; chỉ bật trên máy trình bày hoặc môi trường tin cậy. Nút demo không gọi endpoint đăng nhập và không thay ngưỡng production.
- Ở development, `/docs` là mục lục endpoint tĩnh và `/redoc` chuyển tới đó; Swagger/ReDoc tương tác đã được thay để giữ CSP nghiêm. Production tắt cả hai.
- Chưa có kiểm toán phụ thuộc trực tuyến hay kiểm chứng image Docker thực chạy; không suy diễn rằng hai cổng này đã xanh.
