# Quản lý ngân sách chi tiêu có cảnh báo sớm

Đồ án Hệ thống thông tin gồm sản phẩm FastAPI + SQLite + JavaScript thuần và nghiên cứu dự báo tổng chi cuối tháng, cảnh báo nguy cơ vượt hạn mức. P0 dựng cấu trúc, bảo toàn tài liệu gốc và kiểm toán mâu thuẫn; các phần triển khai nằm ở P1–P7.

## Cấu trúc

- `legacy/`: file gốc chỉ đọc, có SHA-256 để kiểm tra.
- `docs/rules/`: 19 quy tắc BR, 10 use case và ERD 10 thực thể.
- `docs/audit/INCONSISTENCIES.md`: kiểm toán khác biệt giữa các nguồn.
- `src/ngansach/`, `experiments/`: lõi và script nghiên cứu (P1 trở đi).
- `app/`, `web/`: backend và frontend (P4–P5).
- `artifacts/results/`: JSON kết quả thực nghiệm sẽ được sinh từ P1.

## Thiết lập trên Windows PowerShell

Cần Python 3.11 hoặc 3.12 và nguồn gói pip có thể truy cập. Không cần GNU Make.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python scripts/tasks.py setup
python scripts/tasks.py check
python -c "import xgboost, sklearn; print('ok')"
```

Nếu PowerShell chặn kích hoạt, dùng `.\.venv\Scripts\python.exe scripts/tasks.py setup` và `.\.venv\Scripts\python.exe scripts/tasks.py check`. Lệnh `setup` cũng tự tạo `.venv` nếu chưa có; cần gọi bằng Python ≥3.11 (`py -3.11 scripts/tasks.py setup` khi chưa kích hoạt).

## Lệnh dự án

`scripts/tasks.py` là nguồn định nghĩa lệnh. Trên máy có GNU Make, `make check` tương đương `python scripts/tasks.py check`; tương tự cho `setup`, `lint`, `test`, `run`, `exp-quick`, `exp-all`, `e2e`.

`check` lần lượt chạy Ruff lint và format, pytest loại `slow`/`e2e`, kiểm tra truy vết BR/UC và checksum `legacy/`. `exp-quick` chạy tái lập rút gọn; `exp-all` thêm độ nhạy năm seed. Cả hai ghi `artifacts/results/reproduction.json`. `run` và `e2e` vẫn báo chưa triển khai và trả mã 2.

Kiểm thử parity và hồi quy đầy đủ chạy riêng bằng `.\.venv\Scripts\python.exe -m pytest -m slow`. Chẩn đoán trôi kết quả chạy bằng `.\.venv\Scripts\python.exe scripts/diagnose_p1_drift.py --n-jobs 1`, ghi `artifacts/results/p1_drift_diagnosis.json`. Trạng thái `PASS_WITH_ENV_DRIFT` chỉ được dùng khi bản port khớp notebook chạy cùng venv; số vàng cũ và số đo của venv được lưu riêng trong JSON. Kết luận mô phỏng chỉ áp dụng cho các kịch bản đã tạo.

Nguồn hiện tại là dữ liệu mô phỏng và kết luận chỉ áp dụng cho các kịch bản đã tạo. Không dùng tài liệu cũ làm bằng chứng trên hộ gia đình thực tế.
