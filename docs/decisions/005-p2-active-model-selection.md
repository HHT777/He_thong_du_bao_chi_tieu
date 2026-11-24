# 005 — Chọn mô hình chủ động sau lưới E4 đầy đủ

## Bối cảnh

P2 yêu cầu chọn mô hình dùng trong sản phẩm theo chi phí cảnh báo k=3 của cả S0–S3. Trong sandbox chỉ chạy lưới quick 18 ô; lưới đầy đủ là 240 ô và sẽ chạy ngoài sandbox. Số liệu mô phỏng chỉ áp dụng cho các kịch bản đã tạo.

## Lựa chọn

`select_active.py` từ chối chọn khi `e4_robustness.json` chưa có `grid=full`, `status=COMPLETE`, đủ 240 ô. Khi đủ, tính chi phí k=3 trung bình của LR/RF/XGB trên **cùng 240 ô**. Lấy mô hình có trung bình thấp nhất; mô hình đơn giản hơn được chọn nếu chênh lệch so với mô hình tốt nhất không quá một sai số chuẩn của **hiệu chi phí cặp theo ô**. Thứ tự đơn giản: LR, RF, XGB. Lựa chọn này cố định trước khi xem lưới đầy đủ.

Mô hình được chọn huấn luyện lại bằng train+validation S0. Phân vị sai số và ngưỡng khuyến nghị ước lượng trên validation từ mô hình chỉ huấn luyện train. Việc tái huấn luyện trên train+validation có thể làm thay đổi độ phủ hình thức của khoảng conformal; metadata phải nêu hạn chế đó. Không dùng test để hiệu chuẩn hoặc chọn ngưỡng.

## Cách đảo ngược

Nếu cần thay quy tắc chọn, tạo quyết định mới và chạy lại toàn bộ lựa chọn sau khi lưới đầy đủ hoàn tất. Không suy ra mô hình chủ động từ lưới quick.
