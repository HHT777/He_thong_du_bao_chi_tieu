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
