# Kế hoạch phân tích cải tiến quy trình

Mẫu giảng viên `docs/report/template/Mau_bao_cao.docx` giữ năm chương: chương 1 phân tích yêu cầu, chương 2 mô hình hóa, chương 3 thiết kế, chương 4 hiện thực, chương 5 đánh giá. Đề xuất giữ năm chương; đưa phần cải tiến nghiệp vụ vào chương 1–2. Mỗi mô hình phải trả lời một quyết định, không dùng để tăng trang. Chi tiết lớn có thể vào phụ lục vì phụ lục không tính vào 15–25 trang chính.

| Mã | Mô hình | Loại | Nguồn nghiệp vụ | BR/UC | Hiện thực? | Hành động | Vị trí |
|---|---|---|---|---|---|---|---|
| BP01 | Lập kế hoạch/phân bổ | AS-IS | `legacy/Bao_cao_tong_the...docx`, đoạn 53–57 | UC01, BR01–04 | AS-IS là giả thuyết | Viết lại luồng riêng, nêu thu nhập/tiền khả dụng chưa có trong sản phẩm | Ch.1; hình chi tiết phụ lục |
| BP02 | Ghi nhận/theo dõi/kiểm soát | AS-IS | Cùng tệp, đoạn 58–62 | UC02–03, BR05–08 | AS-IS là giả thuyết | Viết lại luồng riêng; phân biệt thanh toán ngoài hệ thống và nhập giao dịch | Ch.1 |
| BP03 | SIPOC của hai luồng | Phân tích | BP01–02 | UC01–03 | Mô hình phân tích, không phải tính năng | Chỉ lập nếu xác định được đầu vào/đầu ra và chủ thể; tách giả định | Phụ lục |
| BP04 | Gap/Root Cause/Problem–Solution Matrix | Phân tích | Bảng vấn đề cũ và chương 1 hiện tại | BR01–19 | Chưa đo nguyên nhân | Một ma trận gọn: vấn đề giả định → nguyên nhân khả dĩ → kiểm soát → bằng chứng; không khẳng định quan hệ nhân quả | Ch.1 |
| BP05 | ECRS cho các bước nhập, kiểm tra, cảnh báo | Phân tích | BP02; code/BR | UC02, UC07–09 | Một phần tự động hóa đã có | Chỉ phân tích bước được bỏ/gộp/sắp xếp/làm đơn giản; lợi ích là kỳ vọng | Ch.1 hoặc phụ lục |
| BP06 | Lập kế hoạch ngân sách TO-BE | TO-BE | BP01, UC01 | BR01–04 | Hạn mức có phiên bản; thu nhập chưa có | Mô hình luồng hạn mức đã hiện thực; ghi thu nhập và tiền khả dụng là đề xuất | Ch.2 |
| BP07 | Ghi nhận/kiểm soát TO-BE | TO-BE | BP02, UC02–10 | BR05–19 | Đã có đa số bước | Mở rộng activity/sequence đã có để thể hiện nghi trùng, nhập muộn, quyết định, đóng kỳ | Ch.2 |
| BP08 | Hoạt động tổng thể và DSS | TO-BE | `16_bpmn_to_be.puml`, app/services | BR09–18 | Dự báo/cảnh báo/đối chiếu có | Nối BP06–07, chỉ ra ai quyết định và hệ thống cung cấp thông tin gì | Ch.2–3 |
| BP09 | RACI và KPI | Đánh giá vận hành | Chương 3 mục 3.4; vai trò chủ ngân sách | UC01–10 | Chưa có vai trò tổ chức thật hoặc số đo KPI | RACI đề xuất gọn; KPI gồm độ đầy đủ dữ liệu, dự báo đúng mốc, phản hồi cảnh báo, lỗi; không tự gán kết quả | Ch.3/5 |
| BP10 | PDCA | Đề xuất vận hành | BP09 | UC09–10 | Chưa vận hành thực địa | Chỉ nêu vòng đánh giá đề xuất nếu có người chịu trách nhiệm và dữ liệu đo | Kết luận/phụ lục |

Chưa chọn các sơ đồ riêng cho từng bước nhỏ (thu nhập, lịch sử phân bổ, báo cáo lịch sử) vì có thể là đề xuất chưa hiện thực. PDF gốc nay có ở `docs/report/`; danh sách 6/8 hoạt động và trang nguồn được ghi trong `LEGACY_REPORT_MAPPING.md`. Cần rà hình PDF trước khi chốt sơ đồ chi tiết.
