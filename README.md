# Quản lý ngân sách chi tiêu có cảnh báo sớm

Đồ án Hệ thống thông tin gồm ứng dụng FastAPI + SQLite + JavaScript thuần và phần nghiên cứu dự báo tổng chi cuối tháng, cảnh báo sớm nguy cơ vượt hạn mức.

## Bài toán và mục tiêu

Việc chỉ xem tổng chi sau khi tháng kết thúc khiến người dùng khó phát hiện sớm nguy cơ vượt ngân sách. Hệ thống gom giao dịch theo kỳ, so với hạn mức, dự báo tổng chi cuối kỳ tại các mốc và lưu quyết định xử lý cảnh báo. Luồng này giúp người dùng kiểm tra, điều chỉnh và truy vết quyết định; dự báo chỉ hỗ trợ quyết định, không thay người dùng quyết định chi tiêu.

**Kiến trúc:** giao diện HTML/CSS/JavaScript thuần → API FastAPI → dịch vụ và hàm nghiệp vụ → SQLite. Alembic quản lý schema; mô hình LR đang dùng được nạp từ `artifacts/models/active.joblib`, cấu hình và giới hạn từ `active.json`. Lõi nghiên cứu trong `src/ngansach/` và `experiments/` tách khỏi API. Không cần bước build frontend.

## Mô tả và cách chạy

Ứng dụng ghi nhận giao dịch theo kỳ ngân sách, tạo dự báo ở các mốc trong tháng, cảnh báo nguy cơ vượt hạn mức và lưu quyết định để đối chiếu. Kết quả nghiên cứu trên dữ liệu mô phỏng **chỉ áp dụng cho các kịch bản đã tạo**; dữ liệu Berka là dòng tiền ra tài khoản ngân hàng, không phải chi tiêu hộ gia đình có phân loại.

Trên Windows PowerShell, dùng Python 3.11 trong môi trường ảo:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python scripts/tasks.py setup
python scripts/tasks.py check
python scripts/tasks.py run
```

Nếu không kích hoạt được môi trường, thay `python` bằng `.\.venv\Scripts\python.exe`. Có thể bật demo bằng `$env:DEMO_MODE='true'` trước khi chạy.

Cấu hình được đọc từ biến môi trường; xem [.env.example](.env.example). Các biến thường dùng là `BUDGET_DATABASE_URL` (mặc định `sqlite:///budget.db`), `BUDGET_HOST`, `BUDGET_PORT`, `DEMO_MODE` và `JWT_SECRET`. Với `APP_ENV=production`, phải đặt `JWT_SECRET` riêng. Tệp `.env` thật và DB cục bộ không được đưa vào Git. Lệnh `run` tự chạy `alembic upgrade head`; nếu khởi động Uvicorn trực tiếp, hãy chạy `.\.venv\Scripts\python.exe -m alembic upgrade head` trước.

## Hướng dẫn sử dụng ứng dụng

Sau khi chạy máy chủ, mở `http://127.0.0.1:8000/`. Có hai cách bắt đầu:

- **Dùng dữ liệu của mình:** chọn **Đăng ký**, tạo tài khoản rồi đăng nhập. Tạo kỳ ngân sách cho tháng cần theo dõi, đặt hạn mức tổng và, nếu cần, tạo nhóm chi cùng hạn mức theo nhóm.
- **Dùng dữ liệu mẫu:** chạy chế độ demo theo hướng dẫn bên dưới rồi bấm **Vào bằng tài khoản demo** ở trang đăng nhập. Màn hình gắn nhãn dữ liệu mô phỏng; **Làm lại dữ liệu demo** đưa tài khoản demo về trạng thái ban đầu sau khi xác nhận. Nút demo không hiện trong chế độ thường.

Luồng sử dụng một kỳ ngân sách:

1. Chọn kỳ ở **Tổng quan**. Xem số đã chi, hạn mức, dự báo cuối kỳ, biểu đồ chi lũy kế và cảnh báo đang mở (nếu có).
2. Ở **Nhóm chi** và **Hạn mức**, tạo nhóm, đặt hạn mức hoặc thêm phiên bản hạn mức mới. Lịch sử hạn mức được giữ lại để đối chiếu về sau.
3. Ở **Giao dịch**, ghi khoản thu/chi với ngày, số tiền và nhóm chi. Nếu giao dịch có dấu hiệu trùng, đọc hộp xác nhận trước khi lưu. Có thể tìm, lọc, sửa hoặc xóa mềm giao dịch; các lần sửa được ghi thành phiên bản. Mục **Rà soát** liệt kê giao dịch cần kiểm tra thêm.
4. Tại các mốc ngày 10, 15, 20 và 25, hệ thống có thể chạy dự báo và phát cảnh báo theo hạn mức đang có. Trong demo, dùng **Sang ngày kế** hoặc **Đến mốc kế** để đi qua các mốc; với tài khoản thường, dự báo được chạy qua API `POST /api/periods/{period_id}/forecasts/run` tại mốc phù hợp (xem [tài liệu API](docs/api.md)).
5. Ở **Cảnh báo**, xem số dự báo, hạn mức và phần giải thích; chọn xác nhận, hoãn hoặc bác bỏ. Bác bỏ phải có lý do. Khi xác nhận, có thể giữ hoặc điều chỉnh hạn mức; điều chỉnh tạo phiên bản mới.
6. Sau ngày cuối tháng, mở **Đóng kỳ & đối chiếu** để đóng kỳ, xem tổng chi thực tế, sai số dự báo và hai cách xác định vượt hạn mức: tại lúc cảnh báo và tại lúc đóng kỳ. **Truy vết** cho biết thứ tự các thay đổi hạn mức, phiên bản giao dịch và quyết định cảnh báo.

Trang **Lab** trình bày kết quả nghiên cứu lấy từ JSON trong `artifacts/results/`. Các con số này phục vụ giải thích mô hình, không phải số chi thực tế của tài khoản đang đăng nhập.

## Kiểm thử và tái lập nghiên cứu

Chạy `.\.venv\Scripts\python.exe scripts/tasks.py check` để kiểm tra Ruff, pytest nhanh, truy vết BR/UC và checksum `legacy/`. Chạy `node --test web/tests` cho hàm frontend, `.\.venv\Scripts\python.exe -m pytest -m e2e -q` khi đã cài Chromium cho Playwright, và `.\.venv\Scripts\python.exe -m pytest -m slow -q` cho nhóm kiểm thử nghiên cứu lâu hơn. Kiểm tra luồng API bằng `.\.venv\Scripts\python.exe scripts/demo_flow.py`.

Dữ liệu mô phỏng được sinh bằng seed và cấu hình trong mã nghiên cứu. `exp-quick` chạy một phần lưới để kiểm tra quy trình; `exp-all` chạy toàn bộ giao thức đã khóa, gồm 240 ô E4, nên mất nhiều thời gian. Kết quả JSON và thông tin tái lập nằm trong `artifacts/results/`; các quyết định chọn mô hình, chính sách cảnh báo và giới hạn được ghi ở [chỉ mục quyết định](docs/decisions/README.md). Kết luận trên dữ liệu mô phỏng **chỉ áp dụng cho các kịch bản đã tạo**. Kiểm tra trên Berka cho kết quả mô hình cây tốt hơn LR trong bối cảnh đó; đây là dòng tiền ra tài khoản ngân hàng, không phải chi tiêu hộ gia đình có phân loại. Model active vẫn là LR theo quyết định 005/012.

## Hệ thống vận hành như thế nào

Trình duyệt gọi API FastAPI; API kiểm tra tài khoản, thực hiện quy tắc nghiệp vụ và lưu dữ liệu vào SQLite. `scripts/tasks.py run` chạy migration Alembic trước khi mở máy chủ. Mỗi người chỉ truy cập được dữ liệu của mình. Số tiền giao dịch và hạn mức trong DB/API là số nguyên đồng.

Dự báo tại ngày `d` chỉ dùng giao dịch có **ngày giao dịch và ngày nhập đều không sau `d`**. Mô hình đang dùng là LR theo [quyết định 005](docs/decisions/005-p2-active-model-selection.md); cảnh báo mặc định dùng chính sách `theta` theo [quyết định 006](docs/decisions/006-alert-policy-selection.md). Kết quả dự báo và hạn mức tại thời điểm phát cảnh báo được lưu để việc sửa giao dịch hoặc đổi hạn mức sau đó không viết lại lịch sử. Khi đóng kỳ, hệ thống đối chiếu dự báo và cảnh báo với tổng chi thực tế. Dự báo là ước lượng có giới hạn, không bảo đảm đúng cho mọi người dùng hoặc mọi tháng.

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
- `artifacts/results/`: JSON kết quả thực nghiệm và dữ liệu hiển thị trong Lab.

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

