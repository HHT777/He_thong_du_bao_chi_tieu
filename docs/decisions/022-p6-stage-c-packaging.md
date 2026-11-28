# 022 — Phạm vi đóng gói Chặng C

## Bối cảnh
Chặng C yêu cầu `all`, `demo`, `clean-check`, Docker, kiểm tra hiệu năng và tài liệu bảo mật. Trên Windows sandbox không cài gói qua mạng, Docker daemon hiện không chạy. Nút demo dùng `seed`/`reset`, không gọi API đăng nhập bị giới hạn 5/60.

## Lựa chọn
- `all` gọi tuần tự `setup`, `check`, `exp-quick`, `e2e` và dừng ở lỗi đầu; `demo` đặt `DEMO_MODE=true` cho tiến trình chạy app, người dùng bấm nút để seed; `clean-check` gọi phép thử checkout tạm của Chặng A. Makefile chỉ ủy quyền cho `tasks.py`.
- Giữ giới hạn đăng nhập production 5/60. Chỉ thêm ngưỡng demo riêng nếu thử thật cho thấy 429 do thao tác seed/reset; frontend vẫn có thông báo tiếng Việt rõ cho mọi 429.
- Docker dùng hai giai đoạn Python 3.11 slim, sao chép đúng mô hình và ba JSON cần cho UI, chạy bằng UID không root; `run` tự migrate SQLite trong volume trước Uvicorn. Build context loại `.env`, dữ liệu thô, DB, venv và Git.
- Hiệu năng đo sau warm-up trên fixture SQLite 12 tháng × 200 giao dịch/tháng, không sửa nghiệp vụ. Báo thời gian thực của từng endpoint; test dùng ngưỡng cảnh báo rộng 500 ms để tránh phụ thuộc tải máy, còn mục tiêu sản phẩm là dưới 200 ms khi đo thực tế.
- Nếu không có Docker daemon hoặc wheel offline, chỉ báo kiểm tra tĩnh / mã thoát thực; không ghi "đã chạy" cho image hay checkout sạch.

## Lý do và cách đảo ngược
Các lệnh chạy thống nhất giúp Windows và CI dùng cùng luồng. Đo hiệu năng tách mục tiêu báo cáo khỏi ngưỡng test để không tạo test chập chờn. Có thể thay nền container, ngưỡng demo hoặc phép đo bằng quyết định mới sau khi có bằng chứng thực chạy.
