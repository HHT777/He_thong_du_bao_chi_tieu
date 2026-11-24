# 003 — Dừng P1 tại chênh lệch số đếm XGBoost

## Bối cảnh

Chạy tái lập nhanh từ notebook XGBoost bằng Python 3.11.9, numpy 2.2.3, pandas 2.2.3, scikit-learn 1.6.1, xgboost 2.1.4. CSV mô phỏng tái sinh trùng byte với `legacy/du_lieu_mo_phong_tieng_viet.csv`; dữ liệu có dạng 4200 × 17 và tập kiểm tra có 276 kỳ vượt. Windows sandbox từ chối joblib tạo worker khi `n_jobs=2` (`WinError 5`), nên bản port dùng `n_jobs=1` cho RF và XGBoost. Không đổi tham số thống kê.

## Chênh lệch

Nguồn số vàng: `tests/golden/legacy_expected.json`; số tái lập: `artifacts/results/reproduction.json`. WAPE XGBoost chênh tối đa 0,0005 (dung sai 0,002); chi phí chênh tối đa 0,00625 (dung sai 0,01). Hai số đếm k=3 không có dung sai cho phép và không khớp:

| Chỉ số | Gốc | Tái lập | Chênh |
| --- | ---: | ---: | ---: |
| XGBoost, k=3, số kỳ báo sai | 124 | 122 | -2 |
| XGBoost, k=3, số kỳ bỏ sót | 20 | 21 | +1 |

## Lựa chọn

Dừng P1, giữ nguyên kết quả FAIL và các tham số. Chưa xác định nguyên nhân là phiên bản thư viện, số luồng hay lỗi port; notebook chỉ ghi Python 3.12.3, không ghi phiên bản các thư viện lúc sinh kết quả. Chưa khẳng định bản port đạt toàn bộ parity.

## Cách đảo ngược

Ở phiên tiếp theo, chạy test parity thực thi chính các ô notebook với `display = lambda *a, **k: None` trong cùng venv và giới hạn luồng để so từng dự báo. Chỉ sửa lỗi port nếu có bằng chứng; không chỉnh seed, mô hình, lưới ngưỡng hay cách chấm điểm cho khớp số vàng.

## Quy tắc quyết định cố định trước D1

Phần này được ghi trước khi chạy `scripts/diagnose_p1_drift.py` và không sửa theo kết quả D1.

1. **Cố định, so khớp tuyệt đối:** CSV/dữ liệu sinh ra phải trùng byte/giá trị; kích thước ba tập phải bằng đúng nguồn; mọi chỉ số của LR, ngoại suy tuyến tính, tỷ lệ lũy kế, “không bao giờ” và “luôn cảnh báo” phải khớp notebook chạy trong cùng venv. Với số vàng chỉ công bố làm tròn, so ở đúng độ chính xác công bố; số đếm, θ và tỷ lệ gốc lưu chính xác phải trùng tuyệt đối. Không cho phép trôi môi trường ở các mục này.
2. **RF và XGBoost so với số vàng cũ:** WAPE (dạng tỷ lệ) ±0,002; chi phí ±0,01; số kỳ báo sai và bỏ sót ±5; θ ±0,02. Spec ban đầu thiếu dung sai số đếm. Số đếm là hàm không liên tục của dự báo tại ngưỡng θ nên có thể nhạy với phiên bản thư viện và số luồng. Dung sai này chỉ dùng để nhận diện trôi môi trường; không thay số vàng cũ.
3. **Điều kiện chấp nhận trôi môi trường:** D1 phải chứng minh dự báo từng dòng của port và notebook trong cùng venv khớp với max sai số tuyệt đối ≤1e-9 cho LR/RF, và max sai số tương đối ≤1e-6 cho XGBoost (`abs(delta) / max(1, abs(notebook))`). Các mảng trung gian (đặc trưng, chia tập, tỷ lệ s, dự báo từng mô hình) phải được kiểm tra. Nếu không khớp, xem là lỗi port và sửa đúng nguồn; không chỉnh tham số mô hình, θ hoặc seed.
4. Chỉ khi (1)–(3) đều đạt mới dùng trạng thái `PASS_WITH_ENV_DRIFT`, giữ số vàng dưới khóa `legacy_reference`, ghi baseline trong venv dưới `env_baseline`. Test hồi quy P2+ so với `env_baseline` bằng WAPE ±1e-6 và số đếm bằng đúng. Nếu không đạt, giữ `FAIL` và báo bảng chênh lệch.
