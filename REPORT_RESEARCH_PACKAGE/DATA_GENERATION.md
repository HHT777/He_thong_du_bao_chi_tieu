# Bộ sinh dữ liệu mô phỏng: những gì mã thực sự tạo

Nguồn chính: `src/ngansach/config.py:SimConfig`, `sim/generator.py:generate_with_daily`, `sim/scenarios.py:generate_scenario`. Cấu hình mặc định có seed **20261116**, **200 hộ**, **24 tháng**, tháng mô phỏng cố định **30 ngày**; điều này không phản ánh lịch thực. Ba tháng đầu chỉ tạo lịch sử; hàng kỳ xuất từ tháng chỉ số 3 đến 23. Bộ sinh **không sinh từng giao dịch riêng**, danh mục chi hoặc `entered_day`; mảng `daily[h,m,d]` là **tổng hợp chi ngày đã làm tròn**.

## Trình tự và công thức

1. `np.random.default_rng(seed)`; mỗi hộ lấy mức chi cơ sở `B_h ~ LogNormal(log(9.000.000), 0,4)`, hệ số chi đầu tháng `E_h ~ U(0;1,2)`, biên hạn mức `M_h ~ U(0;0,14)`.
2. Mùa vụ `S_m`: 1,20 cho tháng 1–2, 1,08 cho tháng 12, còn lại 1. Xu hướng `1 + 0,005m`. Kỳ vọng `μ_hm = B_h S_m(1+0,005m)`.
3. Tổng tháng trung gian `T*_hm = μ_hm exp(Z_hm − σ²/2)`, `Z_hm ~ N(0,σ²)`, mặc định `σ=0,12`. Hệ số `−σ²/2` hiệu chỉnh kỳ vọng nhân.
4. Trọng số ngày `w_hd = (1+E_h exp(−d/6)) × weekend_d`, với `weekend_d=1,2` khi `d mod 7 ≥ 5`, ngược lại 1. Không có lịch thứ thực tế; đây là quy ước theo chỉ số ngày.
5. Chi ngày trước làm tròn `A_hmd = T*_hm × w_hd / Σ_j w_hj × exp(ε_hmd−0,45²/2)`, `ε_hmd ~ N(0,0,45²)` độc lập theo luồng RNG.
6. Xác suất 0,06 thêm một spike vào ngày chỉ số `[4,29]`, cỡ `T* × U(0,15;0,35)`; xác suất 0,06 tạo một chuỗi 3–5 ngày nhân `U(1,8;2,5)` từ vị trí `[4,24]`. Hai cờ ghi nhận việc **đã kích hoạt cơ chế**, không phải kiểm định ngoại lệ thống kê.
7. `A` được làm tròn tới **50.000 VND**. Hạn mức `L_hm = round(μ_hm(1+M_h)/100.000) × 100.000`. **Tổng chi cuối kỳ thật** là tổng 30 giá trị sau làm tròn/cú sốc, có thể khác `T*`. `over_limit = 1[total > L]`; `cross_day` là ngày đầu chi lũy kế **vượt nghiêm ngặt** hạn mức, hoặc 0.
8. Lưu `previous_month`, `previous_three_mean` (làm tròn tới 50.000), tháng trong năm, chi lũy kế ở ngày 5/10/15/20/25/30; sau đó `build_mark_table` tạo 4 hàng mốc cho mỗi kỳ đủ lịch sử.

Các hệ số là **giả định thiết kế của bộ sinh/notebook**, không thấy nguồn khảo sát chứng minh là phân phối chi tiêu hộ gia đình thực. Seed và thứ tự rút số được giữ để đối chiếu notebook (`p1_drift_diagnosis.json`).

| Tham số | Giá trị mặc định | Vai trò và đơn vị |
|---|---:|---|
| `n_households`, `n_months` | 200; 24 | Quy mô hộ và thời gian mô phỏng |
| `base_monthly`, `base_sigma` | 9.000.000 VND; 0,40 | Trung tâm lognormal và độ phân tán giữa hộ |
| `sigma`, `daily_sigma` | 0,12; 0,45 | Nhiễu tháng và nhiễu ngày, vô thứ nguyên |
| `seasonal_jan_feb`, `seasonal_dec`, `trend_per_month` | 1,20; 1,08; 0,005 | Mùa vụ và xu hướng giả định |
| `limit_margin_max` | 0,14 | Cận trên biên hạn mức riêng mỗi hộ |
| `spike_probability`, `streak_probability` | 0,06; 0,06 | Xác suất kích hoạt theo kỳ |
| `round_day`, `round_limit` | 50.000; 100.000 VND | Bước làm tròn dữ liệu ngày/hạn mức |
| `marks` | 10, 15, 20, 25 | Mốc đưa ra dự báo, không phải ngày giao dịch |

## S0–S3

| Kịch bản | Cơ chế đúng mã | Tác động để kiểm tra |
|---|---|---|
| S0 | Bộ sinh gốc, không chỉnh luồng rút số | Mốc tham chiếu mô phỏng |
| S1 | RNG riêng `seed+10000`; chọn một trong ngày 1/5/10/15/25 cho mỗi hộ, chuyển **15–30% tổng tháng** từ các ngày khác sang ngày đó, giữ tổng tháng theo đơn vị 50.000 | Dồn chi theo ngày, thay đổi nhịp trong tháng |
| S2 | RNG riêng; chọn 30% hộ, từ tháng chỉ số 18 nhân chi ngày với `U(0,85;1,15)` rồi làm tròn; hạn mức gốc giữ nguyên | Dịch chuyển mức chi sau train; train tháng 3–15 vì thế giống S0 |
| S3 | Mỗi hộ-tháng xác suất 0,15 thêm khoản 20–60% tổng tháng vào một ngày ngẫu nhiên | Cú sốc tăng tổng chi, đích vượt và thời điểm vượt |

E4 thay `σ ∈ {0,08;0,12;0,18}` cho nhiễu **tháng**, không thay `daily_sigma=0,45`. Ba mức do thiết kế thực nghiệm khóa trước để khảo sát độ nhạy; không phải ước lượng từ dữ liệu thật. Mỗi seed là một bộ mô phỏng mới; **không cộng hộ của các seed để nói có thêm hộ độc lập**.

## Quy mô và mẫu

Từng kịch bản một seed mặc định: **4.800 hộ-tháng được sinh**, **4.200 hàng kỳ đủ lịch sử**, **16.800 hàng mốc**, **7 đặc trưng học**. S0 có **143.995 ô ngày dương trên 144.000 ô ngày** của 24 tháng; đây là ô tổng hợp, không phải số giao dịch. Train có 2.600 kỳ/10.400 hàng mốc, validation và test mỗi tập 800 kỳ/3.200 hàng mốc. Nguồn máy: `EDA_AUDIT.json:overview,split` và `tables/dataset_overview.csv`.

`samples/synthetic_daily_15.csv`, `synthetic_periods_12.csv`, `synthetic_features_12.csv` là mẫu mô phỏng không chứa thông tin cá nhân. Không có mẫu “giao dịch thô” riêng lẻ vì bộ sinh không tạo loại bản ghi đó. Dữ liệu demo của ứng dụng do `app/services/demo_service.py` tạo theo mục đích trình bày, **không phải dữ liệu huấn luyện E4**.

## Từ điển trường của bảng kỳ mô phỏng

| Thuộc tính | Kiểu | Đơn vị | Nguồn gốc/ý nghĩa |
|---|---|---|---|
| `household_id`, `month` | int | chỉ số | Hộ mô phỏng và tháng thứ 0–23; không phải mã người thật |
| `limit` | int64 | VND | Kỳ vọng chi nhân biên riêng hộ, làm tròn 100.000 |
| `total` | int64 | VND | Tổng 30 ngày sau mọi nhiễu/cú sốc/làm tròn; target chỉ biết cuối kỳ |
| `over_limit`, `cross_day` | int | cờ/ngày | `total>limit`; ngày lũy kế đầu tiên vượt, 0 nếu không vượt |
| `previous_month`, `previous_three_mean` | int64 | VND | Lịch sử trước kỳ đang xét; trung bình ba tháng làm tròn |
| `month_of_year` | int | 1–12 | `month mod 12 + 1`, dùng giả định mùa vụ |
| `cumulative_5/10/15/20/25/30` | int64 | VND | Tổng tiền ngày 1..d theo mảng chi ngày |
| `spike`, `streak` | int | cờ | Cơ chế spike/chuỗi chi cao đã được kích hoạt |

`daily[household, month, day]` là mảng `int64` đơn vị VND; bảng kỳ có 17 cột theo mã. `build_mark_table` bổ sung các trường `mark_day`, `cumulative`, biến ngoại suy, tốc độ năm ngày và bảy đặc trưng model; xem `FEATURE_ENGINEERING.md`. File CSV tiếng Việt của notebook chỉ đổi tên/thứ tự cột và dùng UTF-8 có BOM, không bổ sung bản ghi giao dịch.
