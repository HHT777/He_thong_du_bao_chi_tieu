# Hạn chế và hướng phát triển

## Hạn chế đã biết

- Kết quả mô phỏng chỉ áp dụng cho các kịch bản đã tạo; S1–S3 là giả định của đề tài. Số lần thắng theo seed không thay thế CI cặp và kiểm định đã khóa. Nguồn: `docs/generated/rq_summary.md`.
- Dữ liệu Berka là dòng tiền ra tài khoản ngân hàng Séc lịch sử, giao dịch thưa, không phân loại; hạn mức là ngân sách đại diện, không phải chi tiêu hộ gia đình. Kết quả chuyển giao bị giới hạn bởi cách chia thời gian và phân phối dữ liệu. Nguồn: `docs/data_card_berka.md`, `docs/generated/external_validation.md`.
- Mô hình active vẫn là LR theo quyết định 005; kết quả cây tốt hơn LR trên một số phép đo Berka là giới hạn đã biết theo quyết định 012, chưa phải lý do đổi mô hình.
- Độ phủ có điều kiện theo mức dự báo chưa đồng đều; chẩn đoán mốc 25 phù hợp với sai số dị phương và ảnh hưởng cỡ mẫu, nhưng chưa xác định duy nhất nguyên nhân. Nguồn: E3 trong `docs/generated/rq_summary.md`.
- Một số kiểm tra triển khai chưa được xác nhận trong môi trường này: Docker daemon, pip-audit, job CI ngoài máy và chạy nhiều worker. Bộ giới hạn đăng nhập theo IP lưu theo từng tiến trình. Nguồn: `docs/security.md`.
- Thông tin hành chính nhóm còn TODO; tài liệu tham khảo `verified: false` cần người viết kiểm tra nguồn/ấn bản trước khi nộp. Nguồn: `docs/report/project_meta.yaml`, `docs/report/references.yaml`.

## Hướng phát triển đề xuất

1. Thu thập và đánh giá dữ liệu phù hợp với mục đích sử dụng, có đồng thuận và quy trình bảo vệ riêng tư; không coi Berka là đại diện hộ gia đình.
2. Đăng ký trước quyết định mới nếu muốn xem xét lại LR/θ sau khi có dữ liệu hoặc đánh giá độc lập; không sửa quyết định 005/006 theo kết quả đã thấy.
3. Khảo sát độ phủ theo thời gian và phân nhóm được xác định trước; chỉ triển khai biến thể conformal nếu tiêu chí quyết định được đáp ứng lại.
4. Dùng kho đếm giới hạn dùng chung khi triển khai nhiều tiến trình; định nghĩa proxy tin cậy, giám sát và khôi phục DB.
5. Chạy build Docker, pip-audit và workflow CI trên runner có quyền phù hợp; lưu báo cáo môi trường và kết quả thật trước khi tuyên bố sẵn sàng triển khai.
6. Thử nghiệm khả năng sử dụng với người dùng và chỉ đo lợi ích hành vi/kinh tế trong thiết kế nghiên cứu riêng có phê duyệt; hiện chưa có bằng chứng cho các lợi ích đó.

