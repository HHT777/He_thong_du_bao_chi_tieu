# 020 — Phạm vi và cổng CI Chặng A

## Bối cảnh
P6 chia ba chặng; Chặng A chỉ gồm ổn định kiểm thử, CI, truy vết, pre-commit và thử máy sạch. Repo hiện có `check` loại `slow` và `e2e`; chạy CI phải gọi hai nhóm này riêng. Môi trường Windows sandbox không cho cài phụ thuộc qua mạng và có thể chặn Chromium.

## Lựa chọn
- Làm trên nhánh `p6`, giữ nguyên file prompt mới do người dùng cung cấp.
- CI chạy Python 3.11/3.12, kiểm tra Ruff, mypy, coverage theo ngưỡng khóa 90/85/80, Node, Playwright, thực nghiệm quick; lịch đêm chạy slow và reproduce.
- Truy vết sinh từ docstring hàm và tên test đang có; mọi BR/UC phải có liên kết thật. Bảng sinh tự động và kiểm tra nội dung khi chạy `check`.
- Kiểm tra máy sạch dùng checkout tạm và DB riêng; không cho dữ liệu thô, DB hoặc secret vào commit.
- Nếu cổng chưa xanh do lỗi hiện hữu hoặc thiếu công cụ cục bộ, ghi rõ kết quả; không hạ ngưỡng hay bỏ job.

## Lý do và cách đảo ngược
Tách các cổng giúp xác định nguyên nhân thất bại và không đánh đồng kiểm tra nhanh với e2e/slow. Có thể thay workflow, ngưỡng hoặc cấu trúc truy vết bằng quyết định mới và kiểm tra lại; không sửa quyết định này sau khi xem kết quả.
