# AGENTS.md — Quy tắc làm việc cho Codex trong repo này

> Codex đọc file này tự động. Mọi prompt trong `prompts/` đều giả định các quy tắc dưới đây.

## 1. Dự án là gì
Đồ án môn học ngành Hệ thống thông tin: **hệ thống quản lý ngân sách chi tiêu có cảnh báo sớm nguy cơ vượt hạn mức**.
Có 2 nửa phải luôn nhất quán với nhau:
- **Sản phẩm**: FastAPI + SQLite + frontend HTML/JS thuần (ES modules, không build step).
- **Nghiên cứu**: thực nghiệm dự báo tổng chi cuối tháng (RQ1) và cảnh báo sớm (RQ2) trên dữ liệu mô phỏng + dữ liệu ngân hàng thật công khai (Berka/PKDD'99).
Nghiệp vụ gốc: 19 quy tắc BR01–BR19, 10 use case UC01–UC10, ERD 10 thực thể (xem `docs/rules/`).

## 2. Bất biến (vi phạm = làm lại)
1. **Trung thực khoa học.** Không bao giờ sửa số liệu, ngưỡng, seed hay cách chấm điểm để "ra kết luận đẹp". Mọi con số xuất hiện trong tài liệu/UI phải truy ngược được tới một file JSON trong `artifacts/results/`. Nếu kết quả trái kỳ vọng, ghi lại đúng như vậy.
2. **Không khẳng định quá mức.** Học máy chỉ được gọi là "tốt hơn baseline" khi khoảng tin cậy bootstrap (theo hộ/tài khoản) của hiệu số không chứa 0. Dữ liệu mô phỏng luôn kèm câu: *"chỉ áp dụng cho các kịch bản đã tạo"*. Dữ liệu Berka là dòng tiền ra của tài khoản ngân hàng, **không phải** chi tiêu hộ gia đình có phân loại.
3. **Không rò rỉ tương lai.** Dự báo tại ngày `d` chỉ dùng giao dịch có `ngày ≤ d` **và** `ngày nhập ≤ d` (BR06). Mọi thay đổi ở phần dự báo/đặc trưng phải kèm test chứng minh không rò rỉ.
4. **Tái lập được.** Mọi thực nghiệm nhận seed + cấu hình tường minh, ghi vào JSON kết quả cùng phiên bản thư viện và git SHA. Pin phiên bản trong `pyproject.toml`.
5. **Tiền là số nguyên đồng (VND).** Không dùng float cho số tiền trong DB/API; chỉ dùng float trong tính toán thống kê.
6. **Dữ liệu 3 bảng chỉ-thêm-dòng** (`budget_limit`, `transaction_revision`, `decision`): cấm UPDATE/DELETE, thực thi cả ở service lẫn bằng trigger SQLite (BR03, BR07, BR14).
7. **Cô lập dữ liệu người dùng** (BR19): mọi truy vấn lọc theo `user_id`; truy cập chéo trả 404, có test.
8. **Không xóa tài liệu gốc.** `legacy/` chỉ đọc. Không sửa file trong đó (có `CHECKSUMS.sha256`).
9. Không commit: dữ liệu thô Berka, `.env`, `*.db`, khóa bí mật.

## 3. Quy ước
- Python ≥ 3.11, type hints, `ruff` (lint+format), `pytest`. Mã/định danh bằng **tiếng Anh**; UI, tài liệu, thông báo lỗi hiển thị cho người dùng bằng **tiếng Việt** (UTF-8, định dạng `vi-VN`, đơn vị `₫`).
- Mỗi hàm nghiệp vụ có docstring ghi mã quy tắc: `"""BR11, BR12: ..."""`. Mỗi BR có ít nhất 1 test tên chứa mã (`test_br11_...`) hoặc được ghi `N/A` kèm lý do trong `docs/traceability.md`.
- Logic nghiệp vụ là **hàm thuần** trong `app/domain/`, không import FastAPI/SQLAlchemy → test nhanh.
- Commit nhỏ, thông điệp dạng `feat(core): ...`, `fix(app): ...`, `test: ...`, `docs: ...`.

## 4. Lệnh chuẩn (tạo ở prompt P0, giữ ổn định)
`scripts/tasks.py` là nơi định nghĩa lệnh duy nhất. Có thể dùng `make <lệnh>` hoặc `python scripts/tasks.py <lệnh>`; trên Windows không cần cài GNU Make. Chạy `setup` bằng Python ≥3.11, rồi kích hoạt `.venv` trước các lệnh còn lại.
```
make setup      # hoặc python scripts/tasks.py setup; tạo venv + cài phụ thuộc
make lint       # hoặc python scripts/tasks.py lint; ruff check + format --check
make test       # hoặc python scripts/tasks.py test; pytest nhanh (không slow/e2e)
make check      # hoặc python scripts/tasks.py check; lint + test + BR/UC + checksum
make run        # hoặc python scripts/tasks.py run; app P4
make exp-quick  # hoặc python scripts/tasks.py exp-quick; E1–E3, E1 nhiều seed quick, E4 quick
make exp-all    # hoặc python scripts/tasks.py exp-all; E1–E3, E1/E4 đầy đủ, E5
make e2e        # hoặc python scripts/tasks.py e2e; Playwright P6
```
PowerShell: `py -3.11 -m venv .venv`; `.\.venv\Scripts\Activate.ps1`; `python scripts/tasks.py setup`. Nếu PowerShell chặn kích hoạt, gọi `.\.venv\Scripts\python.exe scripts/tasks.py check` trực tiếp.
Trước khi báo "xong": chạy `python scripts/tasks.py check` (và `make check` nếu có Make); phần nào chạy được thì chạy, phần nào không chạy được (mạng, tài nguyên) phải nói rõ.

## 5. Khi gặp điều chưa rõ
Không dừng hỏi. Chọn phương án **bảo thủ và dễ đảo ngược**, ghi quyết định vào `docs/decisions/NNN-ten.md` (bối cảnh, lựa chọn, lý do, cách đảo ngược), rồi tiếp tục. Các tham số nghiệp vụ trạng thái "Đề xuất/Cần chốt" (mốc 10/15/20/25, θ, biên phát lại 5%, ngưỡng rà soát 3×trung vị / 30% hạn mức, định nghĩa "vượt" BR18) phải là **cấu hình**, không hard-code.

## 6. Báo cáo cuối mỗi phiên (bắt buộc, ≤ 40 dòng)
1) File đã tạo/sửa; 2) lệnh đã chạy + kết quả thật; 3) tiêu chí hoàn thành nào đạt / chưa đạt; 4) quyết định đã tự chọn; 5) rủi ro/việc tồn đọng. Không viết "đã hoàn tất" nếu chưa chạy kiểm tra.
