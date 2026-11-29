# Chọn nội dung nghiên cứu cho Word tối đa 25 trang

Đây là đề xuất biên tập, **không chỉnh Word trong nhiệm vụ này**. Báo cáo ngành Hệ thống thông tin cần giữ trọng tâm quy trình nghiệp vụ và giải thích vì sao ML hỗ trợ quyết định. Ưu tiên số liệu có đường dẫn JSON; với hình mô phỏng luôn kèm “chỉ áp dụng cho các kịch bản đã tạo”.

| Nội dung | Giá trị học thuật | Ưu tiên | Trang gợi ý | Bảng/hình |
|---|---|---|---:|---|
| Bài toán một kỳ/mốc, đầu vào–đích–cảnh báo | Làm rõ hồi quy khác quyết định cảnh báo | Cao | 0,5 | Một sơ đồ `diagram_05_forecast_warning.png` |
| Cơ chế sinh dữ liệu và giả định | Chứng minh dữ liệu được dựng như thế nào | Cao | 0,75–1 | Bảng 6 tham số cốt lõi + `diagram_01_synthetic_generation.png` |
| Quy mô kỳ, mốc, train/val/test | Tránh nhầm ngày/giao dịch/mẫu huấn luyện | Cao | 0,5 | `tables/dataset_overview.csv`, `data_split.csv` rút gọn |
| EDA cơ chế S1 và tỷ lệ vượt | Giải thích khó khăn theo kịch bản, không sửa model | Cao | 0,75–1 | **EDA-07** và **EDA-05**; ghi EDA bổ sung hậu nghiệm |
| Bảy đặc trưng và as-of | Thể hiện xử lý dữ liệu và chống rò rỉ | Cao | 0,75 | Bảng 7 dòng từ `feature_dictionary.csv` |
| LR/RF/XGB và hai baseline | Minh bạch cấu hình, không nhận tuning chưa làm | Cao | 0,5 | Bảng model rút gọn |
| E4, CI và chọn LR/θ | Lý do quyết định và trường hợp bất lợi | Rất cao | 1–1,5 | Bảng S0–S3 σ=0,12 + CI S1 + chi phí toàn lưới |
| E6/E7 và Berka | Nêu độ phủ và giới hạn chuyển giao | Cao | 0,75–1 | Bảng nhỏ; không suy lợi ích thực địa |
| EDA-02, EDA-09 | Bổ sung nếu còn chỗ | Trung bình | 0,25–0,5 mỗi hình | Tối đa bốn hình EDA tổng cộng |
| EDA-08 và toàn bộ bảng cấu hình/metrics | Ít giá trị trong báo cáo ngắn, đã có phụ lục/gói này | Thấp | 0 | Giữ ngoài Word |

Trong phần nghiên cứu chính nên dùng **tối đa hai sơ đồ**: (1) bộ sinh dữ liệu và (2) dự báo–cảnh báo. Các sơ đồ feature/split/training chi tiết và toàn bộ 10 CSV để trong phụ lục/gói nghiên cứu. Ước lượng phần nghiên cứu 5–7 trang; phần còn lại dành cho AS-IS/TO-BE, thiết kế và đánh giá hệ thống. Không đưa thêm số liệu chỉ vì còn chỗ.
