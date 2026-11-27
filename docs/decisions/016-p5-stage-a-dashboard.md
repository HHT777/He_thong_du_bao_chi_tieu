# 016 — Nền dashboard P5 Chặng A

## Bối cảnh

API P4 trả overview, giao dịch hiện hành, lịch sử hạn mức, dự báo và cảnh báo; chưa có endpoint chuỗi ngày riêng. Dashboard cần biểu đồ nhưng không được tính lại kết quả nghiên cứu hay dùng dữ liệu tương lai tại mốc đang xem. `demo/seed` hiện tạo kỳ hiện tại rỗng nên không bảo đảm có cảnh báo để trình diễn.

## Lựa chọn

- Frontend gọi đúng các endpoint P4 và dựng chuỗi lũy kế **chỉ cho phần đã qua** từ giao dịch có `txn_date` và `entered_at` không sau ngày đang xem; overview từ API là số KPI có thẩm quyền. Lịch sử hạn mức dùng từng `effective_at` và phiên bản, chỉ với hạn mức tổng. Các forecast/cảnh báo giữ nguyên snapshot do backend trả, không tính lại bằng JavaScript.
- Hash router, token phiên đăng nhập trong bộ nhớ; `localStorage` chỉ lưu theme. Mọi chuỗi giao diện từ `web/js/i18n/vi.js`; node tests chỉ kiểm hàm thuần.
- Mount `StaticFiles` tại `/` sau toàn bộ API route, dùng `index.html` chứa một module script và không có inline script/style.
- Demo hiện tại lấy đường chi từ tháng có tổng lớn nhất trong sáu tháng mô phỏng đã sinh với seed cố định; hạn mức đại diện vẫn tính từ ba tháng gần nhất. Dữ liệu demo chỉ nhằm trình diễn, không thay mô hình, ngưỡng hay kết quả nghiên cứu. Kiểm tra bằng test xem cảnh báo active có xuất hiện ở mốc 15 hoặc 20.

## Lý do và cách đảo ngược

Chuỗi ngày của dashboard phản ánh sổ giao dịch hiện hành và không cố tái dựng các phiên bản lịch sử tại mốc cũ từ API thiếu sự kiện; forecast snapshot hiển thị nguyên giá trị backend. Nếu cần biểu đồ lịch sử as-of chính xác cho giao dịch đã sửa, thêm endpoint chuyên dụng với test BR06 rồi thay nguồn biểu đồ. Có thể đổi cách chọn đường chi demo bằng quyết định mới và test, không sửa kết quả nghiên cứu.
