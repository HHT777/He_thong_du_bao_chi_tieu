# 017 — Kiểm chứng trình duyệt và nguồn dữ liệu demo P5 Chặng A

## Bối cảnh

Chặng A đã tạo dashboard và dùng đường chi của tháng mô phỏng cao nhất trong sáu tháng lịch sử để kỳ demo hiện tại có cảnh báo khi trình diễn. Cần kiểm chứng việc này trên Chromium thật, phân biệt dữ liệu demo với kết quả nghiên cứu.

## Lựa chọn

- Chạy Chromium headless với Uvicorn và SQLite tạm, lấy ảnh sáng 375/768/1280 px và tối 1280 px. Test tách phản hồi lỗi cố ý (401, 500) khỏi smoke bình thường.
- Giữ token JWT chỉ trong bộ nhớ của tab, không ghi vào `localStorage` hay `sessionStorage`; làm mới trang thì cần đăng nhập lại. `localStorage` chỉ lưu theme. Cách này giảm lưu trú token trên máy dùng chung; chấp nhận bất tiện đăng nhập lại.
- Giữ cách chọn tháng tổng chi cao nhất đã mô tả tại quyết định 016. Đây là **dữ liệu demo được cố ý chọn để có cảnh báo**, không phải mẫu đại diện hay bằng chứng nghiên cứu. Không đổi mô hình, θ, mốc, seed, hạn mức hay thuật toán dự báo.
- Kiểm tra tính xác định trên nội dung giao dịch/hạn mức của hai lần seed độc lập với cùng seed và ngày. Không so byte của toàn DB vì Argon2 tạo salt ngẫu nhiên cho mật khẩu và token có thời điểm phát hành.

## Lý do và cách đảo ngược

Luồng demo cần cho người xem thấy cảnh báo thật từ mô hình active, nhưng không được dùng kết quả demo để đưa ra kết luận khoa học. Nếu cần ví dụ đại diện hơn, chọn trước một tiêu chí khác bằng quyết định mới và cập nhật test; không sửa dữ liệu nghiên cứu.
