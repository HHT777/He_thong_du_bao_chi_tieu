# 013 — Khóa cấu hình và hợp đồng nghiệp vụ P4 Chặng A

## Bối cảnh

Quyết định này được ghi trước mã và test Chặng A. `artifacts/models/active.joblib` **đã được Git theo dõi** (`git ls-files`); không cần ngoại lệ ignore hoặc tái huấn luyện. `active.json` ghi mô hình LR, mốc 10/15/20/25, θ khuyến nghị k=3 là 1,01, p* là 0,41, chính sách `theta`. BR08, BR09, BR11, BR13, BR16 và BR18 còn trạng thái Đề xuất/Cần chốt trong tài liệu gốc.

## Cấu hình mặc định, nguồn gốc

| Tên | Mặc định | Nguồn / trạng thái |
| --- | --- | --- |
| `FORECAST_MARKS` | `(10, 15, 20, 25)` | BR09 và `active.json`; Đề xuất |
| `ALERT_THETA` | `1.01` | `active.json.theta3_recommended`, từ validation mô phỏng; Đề xuất |
| `ALERT_P_STAR` | `0.41` | `active.json.p_star3_recommended`, chỉ dùng nếu chọn chính sách xác suất |
| `ALERT_POLICY` | `theta` | quyết định 006 và `active.json` |
| `ALERT_REISSUE_GROWTH` | `0.05` | BR13; Cần chốt |
| `REVIEW_MEDIAN_MULTIPLIER` | `3` | BR16, khi có ít nhất 3 mẫu cùng nhóm; Cần chốt |
| `REVIEW_MIN_SAMPLES` | `3` | BR16; Cần chốt |
| `REVIEW_LIMIT_FRACTION` | `0.30` | BR16; Cần chốt |
| `EXCEED_DEFINITION` | `limit_at_close` | BR18; Cần chốt; đối chiếu luôn tính cả `limit_at_close` và `limit_at_alert` |

Các giá trị nằm trong cấu hình có thể đổi bằng biến môi trường/cấu hình khi triển khai, không rải số trực tiếp trong nghiệp vụ. Tiền và kết quả tiền trong DB/API là số nguyên đồng. θ/p* là hệ số không phải tiền.

## Quy ước thời gian và phiên bản

- Kỳ là tháng dương lịch với `n=28/29/30/31` ngày. Ngoại suy dự phòng dùng `lũy_kế_đến_d / d × n`; không ép mọi tháng về 30 ngày. Mô hình LR active được huấn luyện trên tháng 30 ngày trong mô phỏng; đây là giới hạn khi áp dụng cho tháng có độ dài khác.
- Tại mốc ngày `d`, chỉ dùng giao dịch có **`txn_date ≤ d` và `entered_at` thuộc ngày ≤ d**. Bản sửa/xóa có hiệu lực theo ngày nhập phiên bản; truy vấn as-of trước thời điểm sửa thấy bản cũ. Dữ liệu sau khi đóng kỳ vẫn sửa được qua phiên bản mới và lý do bắt buộc; lịch sử cảnh báo/phiên bản hạn mức không bị viết lại.
- Hạn mức tổng bắt buộc khi chấm cảnh báo; hạn mức nhóm tùy chọn. Tổng nhóm lớn hơn tổng phát cảnh báo tư vấn, không chặn. Ngày hiệu lực phiên bản hạn mức là thời điểm ghi; một cảnh báo lưu khóa ngoại phiên bản đã dùng. Bảng `budget_limit`, `transaction_revision`, `decision` chỉ thêm dòng ở cả tầng nghiệp vụ và trigger SQLite.
- Với BR18, `limit_at_alert` dùng hạn mức được lưu trên cảnh báo được phát sớm nhất của kỳ; nếu kỳ không có cảnh báo, ghi không xác định (`None`) cho phép đo đó, không tự thay bằng hạn mức cuối kỳ. Đối chiếu vẫn tính kết quả chuẩn `limit_at_close`.

## Lý do và cách đảo ngược

Mặc định kế thừa đúng đặc tả/metadata đã chọn, đồng thời giữ các ngưỡng chưa chốt ở một nơi. Việc giữ cả hai định nghĩa BR18 tránh mất thông tin khi quy tắc được chốt sau. Nếu muốn đổi mặc định hoặc cách hiểu, lập quyết định mới và test tương ứng trước khi thay mã; không sửa quyết định này sau khi thấy kết quả kiểm thử.
