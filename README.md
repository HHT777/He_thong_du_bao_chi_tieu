# Quản lý ngân sách chi tiêu có cảnh báo sớm

Đồ án Hệ thống thông tin gồm sản phẩm FastAPI + SQLite + JavaScript thuần và nghiên cứu dự báo tổng chi cuối tháng, cảnh báo nguy cơ vượt hạn mức. P0 dựng cấu trúc, bảo toàn tài liệu gốc và kiểm toán mâu thuẫn; các phần triển khai nằm ở P1–P7.

## Mô tả và cách chạy

Ứng dụng ghi nhận giao dịch theo kỳ ngân sách, tạo dự báo ở các mốc trong tháng, cảnh báo nguy cơ vượt hạn mức và lưu quyết định để đối chiếu. Kết quả nghiên cứu được giới hạn theo các kịch bản đã tạo; dữ liệu Berka là dòng tiền ra tài khoản ngân hàng, không phải chi tiêu hộ gia đình có phân loại.

Trên Windows PowerShell, dùng Python 3.11 trong môi trường ảo:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python scripts/tasks.py setup
python scripts/tasks.py check
python scripts/tasks.py run
```

Nếu không kích hoạt được môi trường, thay `python` bằng `.\.venv\Scripts\python.exe`. Có thể bật demo bằng `$env:DEMO_MODE='true'` trước khi chạy.

## Cấu trúc

- `legacy/`: file gốc chỉ đọc, có SHA-256 để kiểm tra.
- `docs/rules/`: 19 quy tắc BR, 10 use case và ERD 10 thực thể.
- `docs/audit/INCONSISTENCIES.md`: kiểm toán khác biệt giữa các nguồn.
- `docs/report/`: outline, đầu vào, ERD, từ điển, kiểm kê mã và báo cáo kiểm thử tiểu luận.
- `docs/report/template/Mau_bao_cao.docx`: mẫu báo cáo của giảng viên.
- `docs/generated/NUMBERS.json`: số liệu đầu vào có đường dẫn về JSON kết quả.
- `docs/decisions/README.md`: chỉ mục quyết định; `CHANGELOG.md`: các mốc thay đổi.
- `src/ngansach/`, `experiments/`: lõi và script nghiên cứu (P1 trở đi).
- `app/`, `web/`: backend và frontend (P4–P5).
- `artifacts/results/`: JSON kết quả thực nghiệm sẽ được sinh từ P1.

## Ánh xạ mô hình dữ liệu

ERD nguồn và từ điển được sinh từ SQLAlchemy metadata ở `docs/report/generated/erd.puml` và `data_dictionary.md`; dữ liệu đối chiếu migration được kiểm tra trên SQLite tạm. Các thực thể tương ứng bảng thật được liệt kê trong `app/db/models.py`; chi tiết cột và khóa ngoại nằm trong từ điển. Báo cáo tiểu luận đang xây dựng tại `docs/report/`.

## Thiết lập trên Windows PowerShell

Cần Python 3.11 hoặc 3.12 và nguồn gói pip có thể truy cập. Không cần GNU Make.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python scripts/tasks.py setup
python scripts/tasks.py check
python -c "import xgboost, sklearn; print('ok')"
python scripts/tasks.py run
```

Nếu PowerShell chặn kích hoạt, dùng `.\.venv\Scripts\python.exe scripts/tasks.py setup` và `.\.venv\Scripts\python.exe scripts/tasks.py check`. Lệnh `setup` cũng tự tạo `.venv` nếu chưa có; cần gọi bằng Python ≥3.11 (`py -3.11 scripts/tasks.py setup` khi chưa kích hoạt).

## Lệnh dự án

`scripts/tasks.py` là nguồn định nghĩa lệnh. Trên máy có GNU Make, `make check` tương đương `python scripts/tasks.py check`; tương tự cho `setup`, `lint`, `test`, `run`, `exp-quick`, `exp-all`, `e2e`, `all`, `demo`, `clean-check`.

Tạo lại báo cáo và slide từ số liệu, sơ đồ, test và nội dung hiện có bằng `python scripts/tasks.py report`. Lệnh bỏ qua render sơ đồ nếu thiếu Java hoặc `tools/plantuml.jar`; Chromium không sẵn sàng thì báo cáo test ghi rõ e2e chưa chạy. Đầu ra Word là bản nháp; cần điền thông tin nhóm trong `docs/report/project_meta.yaml` rồi chạy `.\.venv\Scripts\python.exe scripts/build_report_docx.py --final` khi chuẩn bị nộp.

Sau khi clone mới, chạy `python scripts/tasks.py setup` rồi `python scripts/tasks.py run`. Lệnh `run` tự chạy `alembic upgrade head` cho DB được cấu hình (mặc định `budget.db`) trước khi mở máy chủ tại `http://127.0.0.1:8000` (có thể đổi cổng bằng `BUDGET_PORT`; `BUDGET_HOST` mặc định là `127.0.0.1`). Nếu khởi động Uvicorn trực tiếp với DB chưa migrate, ứng dụng dừng và yêu cầu chạy `alembic upgrade head`. `e2e` chạy nhóm pytest Playwright và cần Chromium đã cài.

`python scripts/tasks.py all` chạy đúng thứ tự `setup → check → exp-quick → e2e`, dừng ở lỗi đầu. `python scripts/tasks.py clean-check` tạo checkout tạm từ commit hiện tại, chạy `setup`, `run`, đăng ký thử rồi xóa thư mục. Hai lệnh này cần nguồn gói pip hoặc cache đầy đủ; trong sandbox không có mạng và thiếu wheel, chúng không thể chạy trọn vẹn.

## Chạy demo trong 3 bước

1. Đặt `DEMO_MODE=true` trong PowerShell: `$env:DEMO_MODE = "true"` (có thể đặt `DEMO_TODAY=2026-11-01` để cố định tháng trình bày).
2. Chạy `python scripts/tasks.py run`, rồi mở `http://127.0.0.1:8000/`.
3. Bấm **Vào bằng tài khoản demo**. Dữ liệu được sinh từ seed cố định; nút **Làm lại dữ liệu demo** tạo lại dữ liệu mô phỏng ban đầu sau khi xác nhận.

Có thể dùng `python scripts/tasks.py demo` thay bước đặt `DEMO_MODE` và `run`; nút vào tài khoản demo vẫn tạo dữ liệu khi bấm. Nếu máy có Make, `make demo` gọi cùng lệnh.

## Chạy bằng Docker

Trên máy có Docker daemon và có thể tải image/gói, đặt khóa JWT riêng rồi chạy:

```powershell
$env:JWT_SECRET = '<khoa-ngau-nhien-rieng>'
$env:DEMO_MODE = 'true'  # hoặc false
docker compose up --build
```

Mở `http://127.0.0.1:8000/`. Compose dùng volume `budget-data` cho SQLite; tiến trình khởi động chạy Alembic trước Uvicorn. Image chạy bằng user không root, chỉ chứa mô hình và JSON kết quả cần cho UI; `.env`, DB và dữ liệu Berka thô không được sao chép. Xem kiểm tra và giới hạn bảo mật trong `docs/security.md`.

`check` lần lượt chạy Ruff lint và format, pytest loại `slow`/`e2e`, kiểm tra truy vết BR/UC và checksum `legacy/`. `exp-quick` chạy E1–E3, E1 nhiều seed quick (200–202) và lưới E4 quick (18 ô); `exp-all` chạy E1–E3, E1 nhiều seed đầy đủ (200–219), lưới E4 đầy đủ (240 ô) và chọn mô hình E5. Các lệnh ghi JSON vào `artifacts/results/` và hình vào `artifacts/figures/`.

Trong Windows sandbox dùng `python scripts/tasks.py exp-quick` hoặc `make exp-quick` nếu có Make. Mỗi ô E4 được lưu ở `artifacts/results/e4_cells/`; mỗi seed E1 nhiều seed được lưu ở `artifacts/results/e1_seeds/`. Chạy lại tự bỏ qua ô/seed hoàn tất. Có thể chạy riêng `python experiments/e1_multiseed.py --seed 205` hoặc `python experiments/e1_multiseed.py --full` rồi tổng hợp bằng `--aggregate --full` ngoài sandbox. Để chạy lưới E4 đầy đủ ngoài sandbox bằng nhiều tiến trình PowerShell, dùng `powershell -File scripts/run_e4_parallel.ps1 -MaxWorkers 2` sau khi kích hoạt venv. Số tiến trình có thể đổi tùy RAM. Lệnh này chỉ tổng hợp đủ 240 ô; sau đó chạy `python experiments/select_active.py` để chọn E5 và áp dụng quy tắc chính sách cảnh báo đã khóa ở `docs/decisions/006-alert-policy-selection.md`. Chi tiết thời gian dự kiến ở `docs/decisions/004-p2-e4-runtime-and-checkpoints.md`.

Kiểm thử parity và hồi quy đầy đủ chạy riêng bằng `.\.venv\Scripts\python.exe -m pytest -m slow`. Chẩn đoán trôi kết quả chạy bằng `.\.venv\Scripts\python.exe scripts/diagnose_p1_drift.py --n-jobs 1`, ghi `artifacts/results/p1_drift_diagnosis.json`. Trạng thái `PASS_WITH_ENV_DRIFT` chỉ được dùng khi bản port khớp notebook chạy cùng venv; hồi quy S0 dùng `env_baseline` trong `reproduction.json` (WAPE ±1e-6, số đếm đúng tuyệt đối). `legacy_reference` chỉ để đối chiếu lịch sử. Kết luận mô phỏng chỉ áp dụng cho các kịch bản đã tạo.

Nguồn hiện tại là dữ liệu mô phỏng và kết luận chỉ áp dụng cho các kịch bản đã tạo. Không dùng tài liệu cũ làm bằng chứng trên hộ gia đình thực tế.

