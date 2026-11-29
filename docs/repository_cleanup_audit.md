# Kiểm kê repository trước bàn giao

Kiểm kê ngày 29/11/2026 trên nhánh `chore/repository-cleanup-final`, từ commit gốc `0721c5d`. Phạm vi kích thước working directory không tính `.git/` và `.venv/`; không dùng số này làm kích thước bản clone.

## Trạng thái và phân loại

Trước cleanup: 22 thư mục cấp gốc, 752 file được Git theo dõi (43,25 MiB), working directory 194,03 MiB (không tính `.git/`, `.venv/`). `git status --porcelain -uall` báo 156 đường dẫn thay đổi/chưa theo dõi. Không có file `.venv`, cache, `.env`, DB hay dữ liệu Berka thô trong `git ls-files`. Quét mẫu tên khóa riêng, token GitHub và OpenAI trong file văn bản không tìm thấy khớp; đây không phải kiểm toán bí mật toàn lịch sử Git.

Sau cleanup local: 21 thư mục cấp gốc và working directory 162,12 MiB (cùng cách đếm). Đã xóa 639 file `.mypy_cache` (33,43 MB), cache pytest/Ruff và 5 thư mục DB/log tạm do lượt kiểm thử này để lại; cache pytest/Ruff được tạo lại bởi `check`. Không xóa hoặc di chuyển dữ liệu người dùng, `pilot/`, gói nghiên cứu, `legacy/` hay file báo cáo. Số file Git theo dõi chỉ tăng thêm báo cáo audit sau khi commit; các mục chưa commit khác vẫn còn nguyên.

| Path | Mục đích / nơi sử dụng | Git theo dõi? | Kích thước hiện tại | Phân loại, hành động |
|---|---|---:|---:|---|
| `.github/`, `Dockerfile`, `docker-compose.yml`, `.env.example` | CI và triển khai | Có | Nhỏ | KEEP; cấu hình triển khai |
| `app/`, `src/`, `web/` | API, lõi nghiệp vụ/ML, giao diện | Có | Dưới 1 MiB mỗi thư mục | KEEP; phụ thuộc runtime và test |
| `migrations/`, `alembic.ini` | Schema SQLite, trigger | Có | Nhỏ | KEEP; `tasks.py run` gọi Alembic |
| `experiments/`, `scripts/`, `tests/` | Thực nghiệm, tác vụ, kiểm thử | Có | Dưới 2 MiB tổng | KEEP; không thay mã hoặc seed |
| `artifacts/models/` | `active.joblib`, `active.json`, API dự báo | Có | 3 file | KEEP; không đổi mô hình active |
| `artifacts/results/` | Lab, báo cáo, hồi quy, 240 ô E4 | Có | 358 file; `artifacts/` tổng 30,9 MiB | KEEP; các JSON phục vụ truy vết kết quả |
| `data/external/berka/` | Dữ liệu nguồn Berka | Không | `data/` tổng 57,4 MiB | IGNORE; dữ liệu thô không đưa lên Git |
| `pilot/`, `pilot_training_seeds.zip` | CSV bàn giao seed gần đây | Không | 13,1 MiB + 2,8 MiB | REVIEW; giữ local, chưa xóa/chuyển vì còn giá trị bàn giao |
| `docs/` | Quy tắc, quyết định, báo cáo, hình | Một phần | 21,6 MiB | KEEP/REVIEW; nhiều bản nháp chưa commit, không gộp khi chưa đối chiếu |
| `prompts/` | Lịch sử yêu cầu phát triển | Một phần | 0,2 MiB | REVIEW; giữ nguyên để không mất nguồn quyết định |
| `legacy/` | Nguồn cũ và checksum | Có | 2,5 MiB | KEEP; chỉ đọc theo `AGENTS.md` |
| `tools/plantuml.jar` | Render sơ đồ báo cáo | Không | `tools/` tổng 26,7 MiB | KEEP local; `scripts/render_diagrams.py` dùng |
| `codex_pack/` | Gói cũ | Không, đã ignore | Nhỏ | REVIEW; chưa xác minh bản sao ngoài repo |
| `REPORT_RESEARCH_PACKAGE/`, `.zip` | Gói sinh từ `scripts/build_research_package.py` | Không | 2,5 + 1,8 MiB | REVIEW; chứa EDA, chưa xóa khi JSON nguồn còn chưa được Git theo dõi |
| `.mypy_cache/`, `.pytest_cache/`, `.ruff_cache/` | Cache tái tạo được | Không | 31,9 MiB + nhỏ | CLEAN local; không ảnh hưởng nguồn |
| `.coverage`, `.coverage.p6.json` | Kết quả đo độ phủ cục bộ | Không | 0,23 MiB | IGNORE; giữ local để đối chiếu |
| `budget.db` | DB SQLite cục bộ | Không | 0,16 MiB | IGNORE; không xóa dữ liệu người dùng |

## Kiểm tra phụ thuộc trước dọn dẹp

- `app/services/forecast_service.py` nạp `artifacts/models/active.json` và model active; `app/services/lab_service.py` đọc `artifacts/results/e4_robustness.json`, `external_berka.json` và `active.json`.
- `experiments/` và `scripts/build_report_inputs.py` đọc nhiều JSON từ `artifacts/results/`; do đó không loại cả thư mục artifact theo tên.
- `scripts/build_research_package.py` tạo `REPORT_RESEARCH_PACKAGE/` và sao chép `research_audit_eda.json`. JSON EDA này hiện chưa được theo dõi; gói đầu ra được giữ nguyên.
- `scripts/render_diagrams.py` dùng `tools/plantuml.jar`; `legacy/` được xác minh checksum trong `tasks.py check`.
- `.gitignore` giữ ngoại lệ `.env.example` và các tệp artifact đã được theo dõi; chỉ thêm quy tắc cache, môi trường và file tạm. `.gitignore` không thay đổi trạng thái các file đã được Git theo dõi.

## Kiểm thử và ranh giới bàn giao

| Hạng mục | Trước cleanup | Sau cleanup |
|---|---|---|
| `scripts/tasks.py check` | 134 passed, 29 deselected; BR/UC và 12 file legacy đạt | 134 passed, 29 deselected; BR/UC và checksum đạt |
| Frontend Node | Chưa chạy trong lượt audit này | 18 passed |
| Playwright E2E | Chưa chạy trong lượt audit này | 24 passed ngoài sandbox; trong sandbox bị `WinError 5` |
| Pytest slow | Chưa chạy trong lượt audit này | 5 passed |
| `scripts/demo_flow.py` | Chưa chạy trong lượt audit này | Đạt sau khi cập nhật phép kiểm tra trang `/docs` tùy chỉnh |
| Model active và dữ liệu nghiên cứu | Có trong Git và local | Không thay đổi |

Các file đã chỉnh/chưa theo dõi trên `p7` được mang nguyên trạng sang nhánh cleanup; chưa commit thay đổi của người khác. `REPORT_RESEARCH_PACKAGE.zip` trùng mục đích với thư mục đầu ra, và `Bao_cao_tieu_luan.docx`/`Bao_cao_tieu_luan_FINAL.docx` cần đối chiếu nội dung trước khi gộp. Chưa quyết định công bố bản báo cáo, pilot, dữ liệu Berka hoặc gói nghiên cứu chưa theo dõi. Cần kiểm tra remote mới và chính sách công bố tài liệu trước push/merge; `git ls-remote` chưa kết nối được GitHub trong môi trường này.
