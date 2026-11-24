# 012 — Diễn giải kết quả Berka và mô hình active

## Bối cảnh

Trên tập kiểm tra Berka 1998, T1 RF và XGB có WAPE ngày 20 và chi phí cảnh báo k=3 thấp hơn T1 LR ở cả bốn margin; CI bootstrap cặp 95% theo tài khoản của RF−LR và XGB−LR đều nằm dưới 0. Các con số và CI nằm trong `artifacts/results/external_berka.json`. Kết quả này khác kết quả mô phỏng S0 dùng để chọn LR ở quyết định 005. Berka đo dòng tiền ra tài khoản ngân hàng Séc với hạn mức đại diện, không đo chi tiêu hộ gia đình có phân loại.

## Quyết định

Ghi nhận đây là **giới hạn đã biết của khả năng chuyển từ mô phỏng sang Berka**. Mô hình active cho sản phẩm vẫn là **LR** theo quyết định 005; không tái chọn mô hình từ tập kiểm tra Berka. Báo cáo phải nêu cả baseline cảnh báo và mức dịch chuyển phân phối, không suy diễn nguyên nhân RF/XGB thắng từ thành phần giao dịch khi chưa có phép kiểm định nguyên nhân.

## Cách xem xét lại

Nếu muốn đổi mô hình active hoặc định nghĩa hạn mức/dữ liệu, lập **quyết định mới trước khi chạy lại** với tiêu chí và dữ liệu kiểm chứng mới. Giữ nguyên 005, 010 và 011 để bảo toàn lịch sử nghiên cứu.
