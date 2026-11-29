# Tiền xử lý và đặc trưng tại mốc dự báo

## Dữ liệu đi qua những bước nào

| Bước thực tế | Đầu vào | Phương pháp đúng mã | Đầu ra | Lý do |
|---|---|---|---|---|
| Sinh và làm tròn | Mức chi ngẫu nhiên của 200 hộ × 24 tháng | Tổng hợp 30 ngày, làm tròn 50.000 VND; hạn mức làm tròn 100.000 VND | `daily` int64 và bảng kỳ | Tái lập notebook, số tiền mô phỏng rời rạc |
| Lịch sử | Tổng tháng trước hiện tại | Chỉ xuất kỳ khi có ≥3 tháng trước; trung bình ba tháng đã làm tròn | 4.200 kỳ/seed S0 | Đặc trưng lịch sử không lấy tương lai |
| Mốc | Bảng kỳ có `cumulative_5..30` | Tạo một hàng tại 10,15,20,25; chỉ dùng lũy kế đến mốc và 5 ngày trước | 16.800 hàng mốc/seed | Dự báo sớm trong kỳ |
| Chuẩn hóa A0 | Hạn mức cùng kỳ | Chia các lượng dự báo/tổng hợp cho `limit` | Tỷ lệ vô thứ nguyên | Mô hình học mức chi tương đối |
| Chuẩn hóa A1/A2 | Trung bình ba tháng trước | Chia cùng lượng cho `previous_three_mean` | Biến thể E1 | Kiểm tra vai trò hạn mức; A2 vẫn cần mẫu số lịch sử |
| Chia tập | Chỉ số tháng mô phỏng | 3–15 train, 16–19 validation, 20–23 test | Ba tập thời gian | Tránh dùng kết quả kỳ sau trong fit kỳ trước |
| As-of sản phẩm | Các phiên bản giao dịch có ngày giao dịch và ngày nhập | Chỉ giữ `txn_date ≤ d` **và** `entered_at.date() ≤ d`, thêm kiểm tra ngày thuộc kỳ | Đặc trưng suy luận | BR06 chống rò rỉ nhập muộn |

Không thấy `StandardScaler`, one-hot encoding, điền missing, loại ngoại lệ hay feature selection tự động trong luồng LR/RF/XGB. Bảng mô phỏng đủ dữ liệu theo thiết kế; loader Berka kiểm tra cột, ngày và số tiền riêng. Không có bằng chứng xử lý dữ liệu thô theo kiểu `drop_duplicates` cho mô phỏng; khóa hộ-tháng trong EDA bổ sung không trùng.

## Bảy đặc trưng thực sự dùng trong A0/active LR

Ký hiệu `C_d` là chi lũy kế đến ngày `d`; `L` là hạn mức; `P_1` là tổng chi tháng trước; `P_3` là trung bình ba tháng trước. Hằng số **30** là số ngày bộ sinh huấn luyện, không phải số ngày của tháng lịch sản phẩm. Tại inference, mã dùng các phiên bản giao dịch nhìn thấy ở ngày `d` và ghi hạn chế khi tháng lịch không có 30 ngày.

| Feature | Công thức/cách tính A0 | Đơn vị | Ý nghĩa nghiệp vụ | Inference active? |
|---|---|---|---|---|
| `mark_day` | `d ∈ {10,15,20,25}` | ngày | Độ dài phần kỳ đã quan sát | Có |
| `linear_normalized` | `(C_d/d × 30)/L` | tỷ lệ | Tốc độ chi bình quân hiện tại kéo đến 30 ngày | Có |
| `previous_normalized` | `P_1/L` | tỷ lệ | Tháng liền trước so với hạn mức hiện tại | Có |
| `previous_three_normalized` | `P_3/L` | tỷ lệ | Mức lịch sử ngắn hạn | Có |
| `last_five_normalized` | `((C_d−C_(d−5))/5 × 30)/L` | tỷ lệ | Tốc độ chi 5 ngày gần mốc | Có |
| `cumulative_normalized` | `C_d/L` | tỷ lệ | Tỷ lệ hạn mức đã sử dụng | Có |
| `month_of_year` | `month mod 12 + 1` trong mô phỏng | chỉ số tháng | Mùa vụ giả định | Có; inference dùng tháng lịch |

`total`, `cross_day`, `over_limit`, `spike`, `streak` **không ở `FEATURES`**. Đích fit của A0 là `total/limit`; ở A1/A2 là `total/previous_three_mean`. Khi dự báo, hệ số quy đổi được nhân lại mẫu số tương ứng. `total` có mặt trong bảng mốc để **fit/chấm**, không phải đầu vào model. Chú ý `ratio` baseline học trung vị `C_d/total` chỉ trên train: dùng target khi fit baseline là hợp lệ, nhưng dùng tỷ lệ đó trên test để fit lại sẽ rò rỉ và mã không làm vậy.

## Ablation E1 và ví dụ cụ thể

| Cấu hình | Mẫu số | Biến model | Câu hỏi |
|---|---|---|---|
| A0 | Hạn mức | Cả bảy biến | Luồng gốc và active |
| A1 | Trung bình ba tháng trước | Cả bảy biến | Nếu bỏ chuẩn hóa bằng hạn mức thì sao? |
| A2 | Trung bình ba tháng trước | `mark_day`, `linear_normalized`, `last_five_normalized`, `cumulative_normalized` | Bỏ các biến lịch sử **tường minh** và tháng; vẫn dùng lịch sử làm mẫu số |

Ví dụ hộ mô phỏng 0, tháng chỉ số 3, ngày 10: `L=8.400.000`, `C_10=3.200.000`, `C_5=1.650.000`, `P_1=6.550.000`, `P_3=8.900.000` VND. Do đó `linear_normalized=(3.200.000/10×30)/8.400.000=1,142857`, `last_five_normalized=((3.200.000−1.650.000)/5×30)/8.400.000=1,107143`; đích `total/L=8.350.000/8.400.000≈0,994048`. Các con số có trong hai CSV mẫu. Không dùng `C_15`, `C_20`, `C_25` hoặc `total` để tạo feature ngày 10.

Đối chiếu `src/ngansach/features.py:FEATURES,build_mark_table` với `app/domain/forecasting.py:checkpoint_features` và `src/ngansach/forecast_service.py:predict` để kiểm tra training–inference. Lưu ý bản mô phỏng không có entered_day; điều kiện hai ngày được áp dụng cho dữ liệu giao dịch của sản phẩm, không được mô tả là đã đo trên mảng `daily` mô phỏng.
