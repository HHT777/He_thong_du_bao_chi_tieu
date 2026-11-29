# Chia tập, huấn luyện và chọn ngưỡng

## Giao thức thời gian mô phỏng

| Tập | Chỉ số tháng | Hộ/seed | Kỳ/seed | Hàng mốc/seed | Tỷ lệ hàng mốc | Mục đích |
|---|---|---:|---:|---:|---:|---|
| Train | 3–15 | 200 | 2.600 | 10.400 | 61,90% | Fit LR/RF/XGB và trung vị tỷ lệ lũy kế |
| Validation | 16–19 | 200 | 800 | 3.200 | 19,05% | Chọn θ, hiệu chuẩn xác suất/khoảng |
| Test | 20–23 | 200 | 800 | 3.200 | 19,05% | Chấm các cấu hình đã định trước và E4 |

Ba tháng đầu (0–2) tạo lịch sử, không có hàng mốc. **Cùng hộ xuất hiện ở cả ba tập**; chia tách theo thời gian, không phải chia theo hộ độc lập. Bốn hàng mốc của cùng kỳ nằm cùng tập. Giao thức từ `splits.py:temporal_split`, số hàng xác nhận ở `EDA_AUDIT.json:split`. Berka dùng năm lịch thay vì chỉ số tháng, xem `BERKA_ANALYSIS.md`.

## Mô hình, fit và cách dự báo

| Mô hình | Cấu hình cố định đúng mã | Input → target | Kết quả |
|---|---|---|---|
| LR | `sklearn.linear_model.LinearRegression()` | 7 đặc trưng → `total/limit` (A0) | Hồi quy tuyến tính bình phương tối thiểu, nhân lại hạn mức |
| RF | `RandomForestRegressor(n_estimators=300, min_samples_leaf=5, random_state=seed, n_jobs=1)` | Như LR | Trung bình nhiều cây, nhân lại hạn mức |
| XGB | `XGBRegressor(n_estimators=500, max_depth=4, learning_rate=0.05, subsample=0.8, tree_method='hist', random_state=seed, n_jobs=1)` | Như LR | Boosting cây, nhân lại hạn mức |
| Ngoại suy | `C_d/d × 30` | Không fit | Quy tắc đơn giản |
| Tỷ lệ điển hình | `s_d=median_train(C_d/total)`; `C_d/s_d` | Fit bốn `s_d` trên train | Quy tắc đơn giản |

Mã tạo model trong `registry.py:make_models`, fit/predict trong `experiment.py:train_and_predict`, baseline ở `models/baselines.py`. Đây là **cấu hình cố định từ notebook**, không tìm thấy Grid Search hay cross-validation để tối ưu hyperparameter. `random_state=seed` đặt cho RF/XGB; LR không có tham số ngẫu nhiên trong cách gọi. `n_jobs=1` là cấu hình môi trường Windows hiện tại, có kiểm tra parity P1; không thay tham số dự báo để làm đẹp kết quả.

Mỗi thí nghiệm có thể fit lại mô hình theo seed/kịch bản/cấu hình; **số lần fit chính xác toàn repo và thời gian fit tổng cộng chưa được ghi trong một log đầy đủ**. Không suy 240 ô E4 thành 240 model fit: mỗi ô có nhiều model và bước hiệu chuẩn khác. `e4_runtime_benchmark.json` chỉ đo một số ô để ước lượng thời gian, không phải thời gian tổng tất cả lần huấn luyện.

## Ranh giới tránh rò rỉ

- `build_mark_table` chỉ lấy `C_d`, `C_(d−5)`, lịch sử tháng trước và hạn mức hiệu lực; `total` chỉ dùng làm nhãn.
- `typical_ratio` fit **trên train**. `tune_theta` duyệt lưới `0,80..1,20` bước `0,01` **trên validation**; kiểm tra chi phí trên test sau đó.
- Xác suất vượt và khoảng dự báo dùng phần dư validation theo mốc. E6 còn fit mô hình thang sai số trên validation; xem giới hạn phương pháp ở `EXPERIMENT_RESULTS.md`.
- Mã sản phẩm lọc cả `txn_date ≤ d` và `entered_at.date() ≤ d` trong các phiên bản giao dịch; file Berka hiện có không có ngày nhập riêng, nên không có bằng chứng độ trễ nhập ngoài thực tế.
- Chọn active LR dựa trên **chi phí test gộp E4 theo quy tắc 005 đã khóa**. Đây là lựa chọn nghiên cứu từ cùng lưới, **không phải xác nhận độc lập trên một test set chưa từng tham gia lựa chọn**. Mô hình active sau đó fit lại trên train+validation S0; điều này hạn chế bảo đảm độ phủ hình thức của hiệu chuẩn trên validation trước refit.

Artifact triển khai là `artifacts/models/active.joblib` và `active.json`; metadata chứa đặc trưng, mốc, phần dư và khoảng. API chỉ suy luận, không huấn luyện lại khi người dùng nhập giao dịch. Khi thiếu ba tháng lịch sử, domain dùng ngoại suy tuyến tính theo số ngày của tháng lịch và ghi hạn chế.
