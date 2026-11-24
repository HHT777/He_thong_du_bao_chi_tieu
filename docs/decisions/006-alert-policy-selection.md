# 006 — Chọn chính sách cảnh báo cho sản phẩm

## Bối cảnh

P2 đã có hai cách cảnh báo: dự báo điểm vượt `θ × hạn mức` và xác suất vượt với `p*` được chọn trên validation. Lưới E4 đầy đủ chưa chạy. Quy tắc dưới đây được khóa trước khi tính các kết quả P2b; quy tắc chọn **mô hình** trong quyết định 005 giữ nguyên. Dữ liệu mô phỏng chỉ áp dụng cho các kịch bản đã tạo.

## Lựa chọn

Chính sách mặc định là **`theta`** vì dùng ít bước hiệu chuẩn hơn và dễ giải thích hơn. Chỉ chuyển chính sách khuyến nghị sang **`probability`** cho mô hình được chọn theo quyết định 005 khi *đồng thời* thỏa tất cả điều kiện sau trên lưới E4 đầy đủ, tại chi phí `k=3`:

1. Trong **S0**, hiệu chi phí cặp `probability − theta` có CI bootstrap theo hộ 95% nằm hoàn toàn dưới 0 ở ít nhất **2/3** mức σ.
2. Trong **S1**, điều kiện tương tự đúng ở ít nhất **2/3** mức σ.
3. Trong **S2 và S3**, cận trên CI 95% của hiệu chi phí cặp **không lớn hơn 0 ở cả ba mức σ** của từng kịch bản. Đây là cách hiểu bảo thủ, định lượng của “không tệ hơn”.

Ở mỗi ô `(seed, σ, scenario)`, cả hai chính sách dùng cùng mô hình và cùng tập test. `θ` và `p*` được chọn riêng trên validation, không dùng test. Với mỗi tổ hợp `(scenario, σ)`, CI dùng bootstrap phân tầng theo seed: ở mỗi lần lặp, lấy lại 200 hộ có hoàn lại **trong từng seed**, tính hiệu chi phí của toàn bộ 20 seed, rồi lấy phân vị 2,5% và 97,5%. Dùng `B=1000` và seed bootstrap cố định theo `(scenario, σ, model, k)`; cận trên **bằng 0** không đủ cho điều kiện “thấp hơn” ở S0/S1. Kết quả quick chỉ để kiểm tra mã, không được dùng để chọn chính sách.

Nếu thiếu bất kỳ ô, CI, hoặc điều kiện nào, kết quả là **`theta`**. Không thay mô hình, seed, σ, lưới hoặc định nghĩa báo đúng/báo sai/bỏ sót để đổi quyết định.

## Lý do và cách đảo ngược

Xác suất cần hiệu chuẩn thêm và có thể không cải thiện chi phí ổn định khi kịch bản thay đổi; mặc định đơn giản hơn giảm rủi ro triển khai từ một lợi thế tình cờ. Nếu về sau cần tiêu chí khác, tạo quyết định mới trước khi chạy lại toàn bộ so sánh. Quyết định 006 này không được sửa theo kết quả quan sát.
