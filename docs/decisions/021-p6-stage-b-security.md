# 021 — Bảo mật Chặng B

## Bối cảnh
Giao diện là ES modules và CSS tĩnh cùng origin với FastAPI. Argon2id, JWT hết hạn, giới hạn body và lỗi API thống nhất đã có. `APP_ENV=production` hiện yêu cầu `JWT_SECRET` trong môi trường nhưng `/docs`, `/redoc`, `/openapi.json` còn công khai. Repo không dùng thư viện nạp `.env`.

## Lựa chọn
- CSP cho script/style/kết nối/form chỉ cùng origin; không cho inline script/style, plugin hay nhúng iframe. SVG và favicon dùng cùng origin. Thêm `X-Content-Type-Options: nosniff` và `Referrer-Policy: no-referrer` cho mọi phản hồi HTTP.
- CORS mặc định không cho origin khác. `CORS_ALLOWED_ORIGINS` chỉ nhận danh sách origin tường minh, phân tách bằng dấu phẩy; từ chối `*`, đường dẫn, query và origin không phải HTTP(S). Chỉ cho các phương thức và header API đang dùng; không bật cookie credentials.
- Giới hạn 5 lần đăng nhập sai trong 60 giây theo IP kết nối, tại tiến trình hiện tại. Lần kế trả 429. Thành công xóa bộ đếm. `tasks.py run` tắt `proxy-headers` của Uvicorn để không nhận IP từ `X-Forwarded-For` do client tự gửi. Đây là cổng cơ bản; nhiều worker hoặc proxy chia sẻ IP cần kho giới hạn tập trung trước triển khai lớn.
- Đọc `JWT_SECRET` từ biến môi trường trước, nếu không có thì đọc khóa đó trong `.env` tại gốc repo bằng thư viện chuẩn; không ghi khóa vào log. Production từ chối khởi động nếu cả hai thiếu. `APP_ENV` vẫn là biến môi trường để tránh vô tình bật production từ file mẫu.
- Production không đăng ký `/docs`, `/redoc`, `/openapi.json`. Development dùng mục lục endpoint HTML tĩnh tại `/docs` (và `/redoc` chuyển tới đó), có liên kết OpenAPI JSON; không dùng Swagger/ReDoc mặc định vì chúng cần inline script/style và CDN, bị CSP nghiêm chặn. Lỗi máy chủ chỉ ghi loại lỗi, không ghi tham số SQL, mật khẩu, token hay nội dung yêu cầu.

## Lý do và cách đảo ngược
Chính sách cùng origin đủ cho frontend hiện tại và giảm bề mặt tấn công. Hạn chế theo IP dễ kiểm tra, nhưng không phải giải pháp cho nhiều worker; khi cần, thay bằng kho dùng chung qua quyết định mới. Có thể đổi danh sách origin, cửa sổ giới hạn hoặc chính sách CSP bằng cấu hình và test mới mà không thay nghiệp vụ.
