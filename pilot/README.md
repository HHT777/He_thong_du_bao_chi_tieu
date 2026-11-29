# Mẫu pilot từ dữ liệu huấn luyện mô phỏng theo seed

Thư mục `seed_<số>/` chứa **mẫu pilot** lấy từ ma trận train được tái sinh bằng đúng bộ sinh và phép chia thời gian của dự án. Tổng gói khoảng **99.280 hàng** thay vì hơn 3 triệu hàng train đầy đủ. `seeds.csv` liệt kê 26 seed đã dùng trong P1/E1/E2/E3/E4/E5; `manifest.csv` ghi từng file, số hàng mẫu (`rows`), số hàng nguồn (`source_rows`), đặc trưng, SHA-256 và artifact nghiên cứu tương ứng. `metadata.json` ghi cấu hình, Git SHA và hash mã sinh; `export_training_csv.py` là bản sao script dựng. **CSV pilot không phải toàn bộ dữ liệu đã fit mô hình và không phải nguồn mà thực nghiệm cũ đã đọc.**

Tên `train_<scenario>_sigma<σ>_<variant>.csv`:

- E4: seed 200–219, mọi kịch bản S0–S3 và σ 0,08/0,12/0,18, biến thể A0; tổng cộng 240 file.
- E1: cùng các seed 200–219 và seed mặc định 20261116 có thêm A1/A2 tại S0, σ=0,12. A0 dùng hạn mức làm mẫu số; A1/A2 dùng trung bình ba tháng trước. A2 chỉ có bốn đặc trưng học.
- P1 độ nhạy: seed 100–104, S0, σ=0,12, A0. Seed mặc định còn có S0–S3 σ=0,12 để đối chiếu P1/E2.
- `train_validation_S0_sigma0.12_A0.csv` ở seed mặc định là **mẫu từ dữ liệu fit lại mô hình active E5** (tháng 3–19), không được gọi là tập train ban đầu (tháng 3–15).

Mỗi CSV pilot có **340 hàng = 85 hộ-tháng × 4 mốc**. Bộ chọn lấy đều theo tháng rồi rút hộ bằng RNG xác định từ seed/kịch bản/σ, **không dùng target để chọn**; cùng cấu hình A0/A1/A2 dùng cùng tập kỳ. Dữ liệu nguồn train đầy đủ có 10.400 hàng/cấu hình (200 hộ × 13 tháng × 4 mốc); nguồn active refit có 13.600 hàng. `household_id`, `month_index` là khóa để đọc, **không phải đặc trưng model**. `limit_vnd` và `target_total_vnd` là số VND; `target_ratio` là nhãn học (`total/limit` ở A0, `total/previous_three_mean` ở A1/A2). Chỉ các cột trong `features` của manifest được đưa trực tiếp vào `model.fit`. `target_*` chỉ biết sau kỳ; tuyệt đối không dùng chúng làm đặc trưng tại mốc.

Tất cả CSV dùng UTF-8 có BOM để mở trong Excel Windows. Các số như `household_id` là ID mô phỏng, không phải người/tài khoản thật. Dữ liệu mô phỏng **chỉ áp dụng cho các kịch bản đã tạo**. Dữ liệu Berka thật không có trong thư mục này.

Tái tạo hoặc kiểm tra, từ gốc repo:

```powershell
.\.venv\Scripts\python.exe scripts/export_training_csv.py --seed 200
.\.venv\Scripts\python.exe scripts/export_training_csv.py --all
.\.venv\Scripts\python.exe scripts/export_training_csv.py --verify
```

Lệnh `--all` bỏ qua CSV đã có nếu checksum và cấu hình khớp; không huấn luyện mô hình, không ghi đè JSON E1–E7. Có thể chạy từng seed bằng `--seed`. CSV pilot được giữ ngoài Git theo `.gitignore`; khi bàn giao, chép cả thư mục hoặc dùng gói ZIP kèm theo. Muốn tái lập **toàn bộ** ma trận train để fit đúng các mô hình cũ, dùng `scripts/export_training_csv.py:training_matrix` hoặc chạy lại pipeline nghiên cứu; không dùng 340 hàng pilot làm đại diện cho một lần fit cũ.
