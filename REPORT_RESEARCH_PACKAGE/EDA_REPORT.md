# EDA bổ sung hậu nghiệm trên dữ liệu mô phỏng

Phân tích này được chạy **sau** quyết định mô hình 005/006. Kiểm kê các ô code của notebook gốc `legacy/thuc_nghiem_du_bao_ngan_sach.ipynb` thấy các đồ thị kết quả, nhưng không thấy bảng `describe`, histogram hay boxplot EDA trước fit; không có bằng chứng nhóm đã làm bộ EDA trong gói này trước khi chọn mô hình. Tất cả thống kê/hình EDA-01 đến EDA-09 bên dưới dùng **tháng train 3–15** của seed `20261116`, σ=0,12. EDA-12 so sánh ba tập là **mô tả hậu nghiệm**, không dùng để sửa đặc trưng, tham số hay kết luận đã khóa. Dữ liệu mô phỏng **chỉ áp dụng cho các kịch bản đã tạo**. Nguồn số: `EDA_AUDIT.json` và CSV trong `tables/`.

## Chất lượng dữ liệu và quy mô

| Kịch bản | Kỳ train | Hàng mốc train | Ô thiếu trong bảng kỳ | Trùng khóa hộ-tháng | Ô ngày âm | Ô ngày bằng 0 | Kỳ vượt train |
|---|---:|---:|---:|---:|---:|---:|---:|
| S0 | 2.600 | 10.400 | 0 | 0 | 0 | 4 | 948 (36,46%) |
| S1 | 2.600 | 10.400 | 0 | 0 | 0 | 5 | 948 (36,46%) |
| S2 | 2.600 | 10.400 | 0 | 0 | 0 | 4 | 948 (36,46%) |
| S3 | 2.600 | 10.400 | 0 | 0 | 0 | 4 | 1.149 (44,19%) |

Kiểu dữ liệu ở bảng kỳ: `household_id`, `month`, `cross_day`, cờ spike/streak, tháng trong năm và nhãn vượt là số nguyên; tổng chi/hạn mức/lịch sử/lũy kế được ép `int64`. `build_mark_table` tạo tỷ lệ `float`. Không có ngày giao dịch lịch thực hoặc ngày nhập trong bộ sinh, nên **không thể tính tỷ lệ giao dịch nhập muộn từ nó**. Không có quy trình xóa ngoại lệ hoặc điền missing cho mô phỏng. Giá trị ngày trên phân vị 99 là trường hợp do mô phỏng tạo, **không tự coi là lỗi**.

## Thống kê S0 train

| Biến | Count | Mean | SD | Min | Q1 | Median | Q3 | Max |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Chi ngày dương, nghìn VND | 77.996 | 367,37 | 283,78 | 50 | 200 | 300 | 450 | 14.950 |
| Hạn mức, triệu VND | 2.600 | 11,459 | 4,394 | 2,6 | 8,4 | 10,6 | 13,8 | 31,6 |
| Tổng chi kỳ, triệu VND | 2.600 | 11,020 | 4,593 | 2,35 | 7,8 | 10,25 | 13,55 | 38,6 |
| Ngày có chi dương/kỳ | 2.600 | 29,998 | 0,039 | 29 | 30 | 30 | 30 | 30 |
| Tổng chi/hạn mức | 2.600 | 0,964 | 0,164 | 0,521 | 0,851 | 0,946 | 1,058 | 2,052 |

Giá trị chính xác và mọi mốc chi lũy kế ở `tables/descriptive_statistics.csv`; không làm tròn trong CSV. Số ngày có chi gần như luôn 30 là **hệ quả bộ sinh phân bổ chi mỗi ngày**, không giống mật độ giao dịch Berka; EDA-08 vì thế có giá trị mô tả hạn chế.

## Diễn giải từng hình

| Hình | Phát hiện được phép nói | Ý nghĩa và giới hạn |
|---|---|---|
| `eda_01_daily_amount.png` | Trung vị chi ngày dương S0 train 300.000 VND; đuôi phải đến 14,95 triệu | Có ngày chi lớn theo cơ chế spike/streak; không xóa hay gọi là lỗi |
| `eda_02_total_by_scenario.png` | S3 có cú sốc tăng tổng; S1 chỉ chuyển ngày và giữ tổng; S2 chưa tác động ở train | Boxplot không giải thích riêng nguyên nhân sai số của mô hình |
| `eda_03_limits.png` | Trung vị hạn mức S0 train 10,6 triệu VND | Hạn mức cùng xuất phát từ kỳ vọng chi; tương quan không chứng minh ngân sách thực phản ứng như vậy |
| `eda_04_cumulative.png` | Đường lũy kế S1 thay hình dạng dù tổng tháng giữ nguyên | Hỗ trợ **giả thuyết** rằng nhịp dồn theo ngày làm bài toán LR khó hơn; cần phép kiểm tách cơ chế để quy nguyên nhân |
| `eda_05_over_rate.png` | S3 train 44,19% kỳ vượt so với S0/S1/S2 36,46% | Thay đổi nhãn do cú sốc, không ngoại suy tỷ lệ vượt ngoài mô phỏng |
| `eda_06_feature_correlation.png` | Tương quan tuyến tính mô tả tại ngày 20 trên train | Không dùng heatmap chọn lại biến; có biến mục tiêu trong **phân tích** nhưng không trong đầu vào model |
| `eda_07_day_pattern.png` | S1 có đỉnh ở các ngày được chọn trong mã | Đây là kiểm tra trực quan cơ chế sinh, không chứng minh dữ liệu thực dồn đúng ngày đó |
| `eda_08_positive_days.png` | Gần mọi kỳ có 30 ngày dương | Ít giá trị để phân tích số giao dịch; không nên đưa vào bản Word 25 trang |
| `eda_09_limit_total.png` | Có kỳ nằm trên đường `total=limit` | Mô tả nhãn vượt; không xem mối quan hệ này là nhân quả |
| `eda_12_split_posthoc.png` | So phân phối tổng chi giữa train/validation/test | Hậu nghiệm; test chỉ mô tả sau khóa nghiên cứu, không dùng hiệu chỉnh |

**Ưu tiên cho Word:** EDA-07 (cơ chế S1), EDA-02 (kịch bản), EDA-05 (nhãn vượt), EDA-09 (liên hệ hạn mức/đích). Đặt cạnh lời giải thích hạn chế; không thêm tất cả 10 hình vào 25 trang.
