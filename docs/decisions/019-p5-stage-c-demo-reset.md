# 019 — P5 Chặng C: reset dữ liệu demo

## Bối cảnh

Ba bảng `budget_limit`, `transaction_revision`, `decision` chỉ thêm dòng theo BR03/BR07/BR14. Reset bằng cách xóa và ghi lại các dòng của cùng tài khoản sẽ vi phạm bất biến này.

## Lựa chọn

`POST /api/demo/reset` chỉ nhận token của tài khoản demo; tạo tài khoản demo mới cô lập, cùng seed và tháng gốc, rồi giao token mới cho giao diện. Tài khoản cũ được giữ nguyên để bảo toàn truy vết. Dữ liệu sinh (tháng, hạn mức, giao dịch) được chuẩn hóa không gồm ID, token hay băm mật khẩu rồi băm SHA-256; `seed_fingerprint` phải bằng đúng byte giữa lần seed đầu và lần reset. Giao diện chỉ hiện điều khiển khi đã xác định tài khoản có kỳ `simulated_today` trong chế độ demo. Người dùng thường không có nút điều khiển.

## Lý do và cách đảo ngược

Cách này giữ trigger chỉ-thêm-dòng và không xóa dữ liệu người khác. ID/token khác là chủ ý bảo mật; dấu vân tay chứng minh nội dung demo khớp byte. Nếu sau này cần dọn tài khoản demo cũ, thêm chính sách lưu giữ và migration riêng trước khi thay đổi endpoint; không nới trigger.
