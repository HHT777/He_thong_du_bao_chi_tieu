# 007 — Phân tích mức seed và khoảng dự báo chuẩn hóa P2c

## Bối cảnh

E1 có 20 seed S0; E4 đầy đủ cần 20 seed × 3 mức σ × S0–S3. Quy tắc chọn **mô hình** ở quyết định 005 và **chính sách cảnh báo** ở quyết định 006 giữ nguyên. Các bổ sung dưới đây chỉ phục vụ báo cáo và chọn biến thể khoảng dự báo, được khóa trước khi chạy các ô E4 còn thiếu. Dữ liệu mô phỏng chỉ áp dụng cho các kịch bản đã tạo.

## 7a. Phân tích mức seed

Với từng hiệu cặp đã định nghĩa, tính hiệu trên **mỗi seed**, rồi báo trung bình 20 hiệu, CI percentile 95% từ bootstrap **20 seed có hoàn lại**, `B=2000`. Seed bootstrap là số nguyên tạo từ 8 byte đầu SHA-256 của khóa UTF-8 `"20261123|" + metric_key`, lấy modulo `2**32`; không dùng `hash()` của Python. Số seed thắng là số hiệu âm. Kiểm định dấu hai phía chính xác dùng nhị thức p=0,5 trên các hiệu khác 0; hòa loại khỏi mẫu kiểm định, p-value `min(1, 2 × P[Binomial(n, 0,5) ≤ min(thắng, thua)])`. Báo cả số hòa. Không dùng p-value này để thay quyết định 005/006.

Áp dụng cho E1 A1−A0 và A2−A0: WAPE/MAE ở bốn mốc, chi phí k=3, theo LR/RF/XGB. Áp dụng cho E4: RF−LR và XGB−LR về WAPE ở bốn mốc và chi phí k=3; thêm xác suất−θ của **cùng mô hình** về chi phí k=2/3/5. Mỗi hàng báo mức seed **bên cạnh** CI bootstrap theo hộ đã có; không thay thế hoặc gộp hai loại CI. Phân tích E4 chỉ chốt khi đủ 20 seed trong **mọi** tổ hợp kịch bản và σ; quick không dùng để kết luận.

## E6. Conformal-LR chuẩn hóa

Chỉ dùng S0, seed 200–219, σ=0,12, cùng chia tập thời gian P1. Với từng seed và mốc, huấn luyện LR điểm trên train. Trên validation, fit hồi quy tuyến tính `s_raw(ŷ) = a + bŷ` để dự báo `|y−ŷ|`; đặt `s(ŷ) = max(s_raw(ŷ), ε)` với **ε = 50.000 ₫** cố định. Tính điểm phi tuân thủ `|y−ŷ| / s(ŷ)` trên validation và phân vị hữu hạn mẫu ở hạng `ceil((n_val+1) × coverage)` cho mức 80%/90%. Khoảng test là `ŷ ± q × s(ŷ)`. Bản gốc là split conformal LR dùng bán kính tuyệt đối theo mốc như E3. Dùng cùng dự báo và tập test cho hai khoảng.

Đánh giá độ phủ trung bình **20 seed** theo từng mốc và mức danh nghĩa, cùng độ phủ thập phân vị dự báo cao nhất ở mốc 25 (ranh giới thập phân vị tính riêng theo dự báo test của từng seed). Chỉ chọn khoảng chuẩn hóa cho sản phẩm nếu **cả tám** độ phủ chung của bản chuẩn hóa cách mức danh nghĩa không quá **0,03**, **và** hiệu độ phủ nhóm cao nhất mốc 25 `(chuẩn hóa − gốc)` trung bình 20 seed **≥ 0,10**. Ngược lại giữ khoảng gốc và ghi rõ giới hạn. Không thay dự báo điểm, mô hình được chọn theo 005 hay chính sách theo 006.

Vì cùng tập validation dùng để fit `s` và tính phân vị, đây là kiểm tra thực nghiệm, không khẳng định bảo đảm độ phủ split-conformal hình thức. Không dùng test để fit `s`, phân vị, mô hình hay ngưỡng; test chỉ dùng để chấm tiêu chí đã khóa.

## Lý do và cách đảo ngược

Bootstrap theo seed cho thấy độ ổn định qua bộ sinh; bootstrap theo hộ cho thấy bất định của hộ trong các seed đã cho. Hai cách đo trả lời câu hỏi khác nhau. Chuẩn hóa phần dư chỉ đáng đưa vào sản phẩm nếu sửa được thiếu phủ ở mức chi cao mà vẫn giữ độ phủ chung. Nếu cần thay tiêu chí, ghi quyết định mới trước khi chạy lại; không sửa quyết định này theo kết quả quan sát.
