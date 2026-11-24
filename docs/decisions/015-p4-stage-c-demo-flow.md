# 015 — Luồng demo HTTP có thể chạy lại

## Bối cảnh

Chặng C cần xác thực lại người dùng demo qua `/api/auth/login` và đi tới ngày 30 rồi đóng kỳ. Hiện `/api/demo/seed` chỉ trả token, không có thông tin để đăng nhập bằng mật khẩu; ngày thực tế có thể thuộc tháng dưới 30 ngày.

## Lựa chọn

- Chỉ trong `DEMO_MODE=true`, `/api/demo/seed` nhận tùy chọn `email` và `password` do bên gọi tạo. Service chỉ lưu băm Argon2id. Khi không truyền body, hành vi cũ (email và mật khẩu ngẫu nhiên) giữ nguyên. Không trả mật khẩu trong response và không in mật khẩu trong script.
- `DEMO_TODAY` là ngày tùy chọn cho đồng hồ demo; script dùng `2026-11-01` để tháng có đúng 30 ngày. Đồng hồ sản xuất không đọc biến này.
- Script tạo DB SQLite tạm bằng đường dẫn tương đối, chạy migration, khởi động Uvicorn trên cổng rảnh, kiểm tra mọi phản hồi bằng httpx và luôn dừng tiến trình trong `finally`.

## Lý do và cách đảo ngược

Lựa chọn này cho phép kiểm chứng login và đóng kỳ thật mà không thay ngưỡng, seed, mô hình hay dữ liệu nghiên cứu. Có thể bỏ hai tùy chọn demo sau khi có tài khoản thử nghiệm do người dùng tự tạo; luồng sản xuất vẫn dùng ngày thực và `JWT_SECRET` từ môi trường.
