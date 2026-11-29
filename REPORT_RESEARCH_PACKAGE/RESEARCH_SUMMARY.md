# Kiểm toán quá trình nghiên cứu dự báo và cảnh báo ngân sách

**Phạm vi.** Tài liệu tái dựng việc đã làm từ mã, cấu hình, quyết định và JSON thực nghiệm. EDA trong gói này là **phân tích bổ sung hậu nghiệm** để giải thích dữ liệu, không tham gia chọn đặc trưng, mô hình hay ngưỡng. Dữ liệu mô phỏng **chỉ áp dụng cho các kịch bản đã tạo**. Berka là dòng tiền ra tài khoản ngân hàng Séc, **không phải chi tiêu hộ gia đình có phân loại**.

## 1. Quá trình đã thực hiện

| Giai đoạn | Công việc thực tế | Phương pháp/sản phẩm | Kiểm chứng |
|---|---|---|---|
| Hiểu nghiệp vụ | Đặt bài toán dự báo tổng chi cuối kỳ và cảnh báo trước khi vượt hạn mức | BR06, BR09–BR12; mốc ngày 10/15/20/25 | Mã domain, `docs/rules/BR.md` |
| Hiểu dữ liệu | Đối chiếu notebook gốc, dữ liệu mô phỏng; sau đó kiểm tra cột, nhãn ghi nợ và năm Berka | `reproduction.json`, `berka_source_inspection.json` | Có; phân tích hệ thống ban đầu không tương đương EDA đầy đủ |
| Sinh dữ liệu | Tạo 200 hộ × 24 tháng × 30 tổng hợp ngày; 3 tháng đầu dành cho lịch sử; S1–S3 là giả định bổ sung | `generator.py`, `scenarios.py` | So notebook và port trong `p1_drift_diagnosis.json` |
| Chuẩn bị dữ liệu | Tổng hợp kỳ, chi lũy kế và 4 mốc; chia theo chỉ số tháng | `features.py`, `splits.py` | Mã và test rò rỉ |
| EDA | Trước đây có đồ thị kết quả E1–E4 và chẩn đoán độ phủ mốc 25; **gói này thêm EDA mô tả** trên train | `EDA_AUDIT.json`, `figures/eda_*.png` | Bổ sung sau khi quyết định mô hình đã khóa |
| Đặc trưng | Bảy biến mốc, nhịp chi, lịch sử và tháng; thí nghiệm A0/A1/A2 | `features.py`, E1 | Có; chi tiết ở `FEATURE_ENGINEERING.md` |
| Mô hình | Fit `LinearRegression`, `RandomForestRegressor`, `XGBRegressor`; hai quy tắc đối chứng | `registry.py`, `baselines.py` | Cấu hình cố định, không có Grid Search |
| Đánh giá | WAPE, MAE, chi phí cảnh báo, độ phủ, Brier/ECE, bootstrap cặp | E1–E7 JSON | E4 đủ 240/240 ô |
| Chọn mô hình | Chi phí k=3 toàn lưới và quy tắc sai số chuẩn/đơn giản; chính sách cảnh báo riêng | Quyết định 005/006; `select_active.json` | Chọn LR, θ |
| Kiểm tra ngoài | T1 fit trên Berka; T2 dùng mô hình fit trên mô phỏng, không fit lại điểm | `external_berka.json` | Bốn margin cố định; năm train 1993–96, val 1997, test 1998 |
| Tích hợp | Lưu `active.joblib` và `active.json`; API xây đặc trưng as-of, suy luận và ghi cảnh báo/quyết định | `forecast_service.py`, `app/domain/forecasting.py` | Có fallback khi thiếu lịch sử; không có huấn luyện online |

Chuỗi trên **có thể được hệ thống hóa theo CRISP-DM** (hiểu nghiệp vụ, hiểu/chuẩn bị dữ liệu, mô hình, đánh giá, triển khai). Không tìm thấy bằng chứng nhóm từng tuyên bố áp dụng CRISP-DM chính thức từ đầu; đây là cách trình bày lại hậu nghiệm.

## 2. Bài toán và đơn vị quan sát

Một kỳ = một hộ mô phỏng trong một tháng 30 ngày. Tại mốc `d ∈ {10,15,20,25}`, đầu vào là hạn mức, lịch sử ba tháng, chi lũy kế chỉ đến `d` và tháng trong năm; đầu ra hồi quy là **tổng chi cả tháng**. Mô hình học `total/limit`, sau dự báo nhân lại hạn mức để có đơn vị VND. Hồi quy phù hợp vì đích là số tiền liên tục; nhãn vượt `total > limit` dùng cho chấm cảnh báo, không phải đích trực tiếp của LR/RF/XGB. Với dữ liệu sản phẩm, còn cần ngày nhập `≤ d`; mốc đã qua không dùng giao dịch nhập về sau.

Ví dụ sinh thực bằng seed `20261116`, S0, hộ mô phỏng 0, tháng chỉ số 3: hạn mức **8.400.000 VND**, chi đến ngày 10 **3.200.000 VND**, lịch sử tháng trước **6.550.000 VND**, trung bình ba tháng trước **8.900.000 VND**; vector tại ngày 10 có `linear_normalized=1,142857`, `cumulative_normalized=0,380952`. Tổng chi cuối kỳ (đích chỉ biết sau kỳ) **8.350.000 VND**, nên **không vượt**. Nguồn: `samples/synthetic_periods_12.csv`, `samples/synthetic_features_12.csv`; đây là **ví dụ đầu vào/đích**, không phải một dự báo được mô hình tính trong gói này.

## 3. Quy mô và phát hiện chính

S0 một seed có **4.800 hộ-tháng được sinh**, trong đó **4.200 kỳ có đủ ba tháng lịch sử** và **16.800 hàng mốc**; train/validation/test lần lượt **10.400/3.200/3.200** hàng mốc. Mỗi giá trị trong mảng 30 ngày là **tổng hợp chi ngày**, không chứng minh số giao dịch riêng lẻ. Số ngày có chi dương của toàn bộ 24 tháng S0 là 143.995/144.000 ô ngày; không gọi các ô đó là giao dịch. Chi tiết từng kịch bản ở `tables/dataset_overview.csv`.

Trong E4 đủ 20 seed × 3 σ × 4 kịch bản, chi phí k=3 trung bình toàn lưới là LR **0,226719**, RF **0,227042**, XGB **0,229693** (`select_active.json`). LR được chọn theo quyết định 005; θ được giữ theo 006 vì chính sách xác suất không thỏa tất cả điều kiện CI, dù có ô tốt hơn. Ở S1, mô hình cây dự báo tốt hơn LR trong cấu hình đã thử; đó không phải bằng chứng chúng luôn hơn ở S0/S2/S3. E1 XGB A2 có WAPE trung bình giảm nhưng chỉ thắng 14/20 seed và p dấu hai phía **0,115318**; diễn giải theo seed chưa vững.

E6 chọn biến thể khoảng conformal chuẩn hóa cho sản phẩm theo tiêu chí khóa trước: độ phủ 90% ở nhóm dự báo cao nhất ngày 25 S0 tăng **0,6425 → 0,9025**; E7 kiểm tra ngoài S0. Các khoảng không được nhận là có bảo đảm độ phủ hình thức vì cùng validation dùng fit thang và phân vị, rồi mô hình điểm được fit lại.

Berka tại margin mặc định 0,05: WAPE ngày 20 của T1 LR/RF/XGB lần lượt **0,308230 / 0,275977 / 0,277554**; chi phí k=3 **0,907771 / 0,760410 / 0,742033**. CI cặp theo **tài khoản** của RF−LR và XGB−LR ở hai chỉ số này dưới 0. Kết quả trái thứ hạng mô phỏng S0 là giới hạn chuyển giao đã ghi ở quyết định 012; không tự thay active LR.

## 4. Giới hạn và cách dùng gói

- Mô phỏng có hộ/tháng và tổng hợp chi ngày, không có giao dịch thực, loại chi hoặc ngày nhập muộn; các phép kiểm nhập muộn thuộc sản phẩm và fixture.
- EDA mới chỉ để mô tả hậu nghiệm; hình test split không dùng điều chỉnh mô hình. Tương quan giữa hạn mức và tổng chi không chứng minh nhân quả.
- Test E4 đã tham gia quy tắc chọn mô hình toàn lưới; vì vậy điểm E4 không phải xác nhận độc lập của mô hình cuối.
- Chi phí cảnh báo là hàm mất mát quy ước `(báo sai + k × bỏ sót)/số kỳ`, không phải tiền thiệt hại thực tế.
- Thời gian fit tổng cộng và số lần fit chính xác qua mọi checkpoint không có log đầy đủ; không suy từ 240 ô thành 240 lần fit.

Xem `EVIDENCE_MAPPING.md` và `tables/` để truy mọi số. Sinh lại phần EDA/tables/hình bằng `.\.venv\Scripts\python.exe scripts/build_research_package.py`; script không chạy lại E1–E7, không ghi đè JSON thực nghiệm đã khóa.
