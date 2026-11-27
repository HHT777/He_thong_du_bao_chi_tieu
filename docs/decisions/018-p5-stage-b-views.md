# 018 — Màn nghiệp vụ P5 Chặng B

## Bối cảnh

API P4 đã có các thao tác giao dịch, hạn mức, nhóm chi, cảnh báo, rà soát, đóng kỳ, đối chiếu và truy vết. Frontend Chặng A mới hiển thị Dashboard.

## Lựa chọn

- Dùng các route hash riêng cho tám màn: Dashboard, Giao dịch, Hạn mức, Nhóm chi, Cảnh báo, Rà soát, Đóng kỳ, Truy vết. Mọi màn dùng chung bộ chọn kỳ và shell; API vẫn là nguồn dữ liệu duy nhất.
- Giao dịch nghi trùng: chỉ sau phản hồi `409 needs_confirmation` mới mở hộp xác nhận, rồi gửi lại cùng payload với `force=true`. Các phản hồi 409 này là lỗi có chủ đích trong test.
- Bác bỏ cảnh báo kiểm tra lý do ngay tại trường trước khi gửi; điều chỉnh hạn mức cần số nguyên dương. Hạn mức nhóm vượt tổng chỉ hiện cảnh báo BR02 từ API, không chặn thao tác.
- Màn đối chiếu chỉ gọi endpoint sau khi kỳ đóng để tránh 404 dự kiến. Hiển thị song song `exceed_close` và `exceed_alert`, cùng định nghĩa được chọn trong JSON, không tính lại.
- Nhãn “Dữ liệu demo — mô phỏng” hiện trên Dashboard khi danh sách kỳ có `simulated_today`, đặc trưng chỉ có ở tài khoản demo. Nếu API sau này tách cờ demo rõ hơn, thay phép nhận biết này.
- Trên mobile, tăng đệm đáy của nội dung và cho thanh điều hướng cuộn ngang; test ở 375 px phải cuộn tới đáy và xác nhận nội dung cuối không bị che.

## Lý do và cách đảo ngược

Các lựa chọn giữ nguyên quy tắc P4 và dựa vào dữ liệu API. Khi backend cung cấp endpoint cờ demo, chuyển từ `simulated_today` sang cờ đó với test tương ứng. Có thể thay hash router bằng History API khi có cấu hình fallback máy chủ.
