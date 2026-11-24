# 014 — Ranh giới API và chế độ demo P4 Chặng B

## Bối cảnh

Chặng A đã khóa quy tắc thuần và migration. Chặng B thêm dịch vụ, HTTP và xác thực. `active.json` hiện chưa có khóa `known_limitations` nhưng có `calibration_note`; không tự tạo giới hạn khoa học mới. `artifacts/models/active.joblib` nằm trong Git.

## Lựa chọn

- Xác thực: Argon2id qua `argon2-cffi`; JWT HS256 có `sub`, `iat`, `exp`, `iss`, kiểm tra hết hạn và người dùng còn tồn tại. `JWT_SECRET` lấy từ môi trường; nếu không đặt, mỗi tiến trình tự tạo khóa ngẫu nhiên, token không dùng lại được sau khi khởi động lại. Không commit khóa. Mọi lỗi API trả `{code, message}` bằng tiếng Việt.
- DB: SQLite theo `BUDGET_DATABASE_URL` (mặc định đường dẫn tương đối `budget.db`); migration là bước tạo schema. Test dùng DB tạm riêng. Mọi service truy cập kỳ/giao dịch/dự báo/cảnh báo bằng điều kiện sở hữu `user_id`; đối tượng chéo trả 404. Ba bảng chỉ thêm dòng không có đường UPDATE/DELETE ở service; trigger Chặng A là tầng bảo vệ thứ hai.
- Dự báo: service dựng lịch sử tháng đã có của cùng người dùng và ảnh giao dịch tại mốc; gọi `app/domain/forecasting.py` với hàm `ngansach.forecast_service.predict` được tiêm vào để có thể test giả. Lưu dự báo duy nhất theo kỳ+mốc+phiên bản hạn mức+`data_as_of`. `forecast.limitations[]` gồm giới hạn domain, danh sách `known_limitations` nếu metadata có, và `calibration_note` nếu có. `p_exceed` chỉ là thông tin tham khảo, nhãn “ước lượng hiệu chuẩn trên dữ liệu mô phỏng”; cảnh báo mặc định vẫn dùng `theta`.
- Clock: sản xuất dùng ngày thực; `DEMO_MODE=true` cho phép `simulated_today` trên kỳ demo. Seed demo tạo **sáu tháng lịch sử** từ `generate_with_daily` với seed tường minh, phân bổ tiền theo nhóm 0,38/0,20/0,14/0,12/0,06/0,10 bằng số nguyên đồng, 1–3 giao dịch/ngày; ngày nhập trễ 0–2 ngày. Lịch 30 ngày của bộ sinh được kẹp theo độ dài tháng thật. `advance` đi qua từng ngày và chạy mỗi mốc đi qua đúng một lần. Endpoint demo chỉ đăng ký khi bật chế độ này.
- Lỗi cạnh tranh/khóa: service xử lý `IntegrityError` thành lỗi nghiệp vụ; không tiết lộ SQL/stack trace. `409 needs_confirmation` dành cho giao dịch nghi trùng. Sửa/xóa giao dịch sau khi đóng kỳ đòi lý do, ghi phiên bản; không sửa cảnh báo cũ.

## Lý do và cách đảo ngược

Lựa chọn giữ logic trong domain/service, router chỉ đọc input và trả output. Seed demo tách khỏi dữ liệu người dùng. Muốn đổi hợp đồng, tạo quyết định mới và test trước khi sửa; không sửa quyết định 005/006/013.
