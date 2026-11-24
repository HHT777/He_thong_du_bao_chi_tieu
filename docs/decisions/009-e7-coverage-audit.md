# 009 — Kiểm tra độ phủ ngoài S0 với mô hình active cố định

## Bối cảnh

P2d yêu cầu đo E7 trên S1–S3, seed 200–219, σ=0,12, giữ nguyên mô hình và hai biến thể khoảng dự báo. Cụm “mô hình active” có thể hiểu là mô hình đã lưu trong `active.joblib` hoặc huấn luyện lại LR theo từng seed. Chọn cách thứ nhất để đo đúng hành vi của mô hình sản phẩm đã chốt, không thay quyết định 005/006/007.

## Lựa chọn

Đọc một `active.joblib` LR cố định; ghi SHA-256 của file vào mọi checkpoint. Với từng seed/kịch bản, sinh dữ liệu và chia train/validation/test theo P1. Không fit lại LR. Dự báo trên validation và test bằng mô hình active, nhân với hạn mức của từng dòng. Dùng validation của **chính kịch bản đó** để hiệu chuẩn bán kính conformal gốc và thang sai số cùng phân vị conformal chuẩn hóa đúng thuật toán E6 (ε=50.000 ₫); test chỉ để đo độ phủ. Đo mức 80%/90% ở ngày 10/15/20/25; thập phân vị dự báo cao nhất lấy từ test riêng mỗi seed ở ngày 25.

Mỗi tổ hợp kịch bản/seed có JSON checkpoint. Trung bình và CI percentile 95% của độ phủ lấy mẫu lại 20 **seed** có hoàn lại, B=2000. Seed bootstrap cho mỗi khóa chỉ số là 8 byte đầu SHA-256 của chuỗi UTF-8 `"20261124|" + metric_key`, modulo `2**32`. Đây là phân tích mô tả, không phải tiêu chí đổi mô hình/chính sách/khoảng. Nếu độ phủ trung bình của khoảng **active chuẩn hóa** ở bất kỳ mốc/mức nào thuộc S2 thấp hơn danh nghĩa quá 0,05, ghi rõ các mốc/mức đó vào `active.json.known_limitations`; không sửa phương pháp.

## Giới hạn và cách đảo ngược

Hiệu chuẩn lại bằng validation từng kịch bản giả định rằng nhãn validation của kịch bản mới có sẵn. Kết quả không đo tình huống chuyển miền không có nhãn, không bảo đảm độ phủ hình thức vì cùng validation dùng fit thang và phân vị. Dữ liệu mô phỏng **chỉ áp dụng cho các kịch bản đã tạo**. Nếu cần đánh giá mô hình huấn luyện lại hoặc không có validation mới, tạo một thực nghiệm và quyết định khác; giữ E7 nguyên trạng.
