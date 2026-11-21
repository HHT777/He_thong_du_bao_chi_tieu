# Quản lý ngân sách chi tiêu có cảnh báo sớm

Đồ án Hệ thống thông tin gồm sản phẩm FastAPI + SQLite + JavaScript thuần và nghiên cứu dự báo tổng chi cuối tháng, cảnh báo nguy cơ vượt hạn mức. P0 mới dựng cấu trúc, bảo toàn tài liệu gốc và kiểm toán mâu thuẫn; các phần triển khai nằm ở P1–P7.

## Cấu trúc

- `legacy/`: file gốc chỉ đọc, có SHA-256 để kiểm tra.
- `docs/rules/`: 19 quy tắc BR, 10 use case và ERD 10 thực thể.
- `docs/audit/INCONSISTENCIES.md`: kiểm toán khác biệt giữa các nguồn.
- `src/ngansach/`, `experiments/`: lõi và script nghiên cứu (P1 trở đi).
- `app/`, `web/`: backend và frontend (P4–P5).
- `artifacts/results/`: JSON kết quả thực nghiệm sẽ được sinh từ P1.

## Lệnh dự kiến

Yêu cầu Python ≥3.11 và GNU Make. `make setup` tạo `.venv` và cài các phụ thuộc đã pin; `make check` chạy Ruff, pytest, kiểm tra truy vết BR/UC và checksum. Các target `run`, `exp-quick`, `exp-all`, `e2e` sẽ được triển khai ở phase tương ứng.

Nguồn hiện tại là dữ liệu mô phỏng và kết luận chỉ áp dụng cho các kịch bản đã tạo. Không dùng tài liệu cũ làm bằng chứng trên hộ gia đình thực tế.
