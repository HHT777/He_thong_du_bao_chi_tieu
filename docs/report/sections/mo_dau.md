# Mở đầu

## Bối cảnh và lý do chọn đề tài

Theo dõi ngân sách cần liên kết hạn mức, giao dịch, thời điểm ghi nhận và quyết định xử lý khi chi tiêu có nguy cơ vượt mức. Nếu tổng hợp chỉ thực hiện ở cuối kỳ, người dùng có thể thiếu thông tin để xem xét sớm. Đây là động cơ thiết kế của đề tài, không phải kết luận từ khảo sát người dùng: quy trình AS-IS trong tài liệu hiện có vẫn là giả định chưa được xác nhận bằng phỏng vấn hay dữ liệu thực địa.

Đồ án xây dựng nguyên mẫu quản lý ngân sách có dự báo và cảnh báo sớm, đồng thời đánh giá phương pháp dự báo theo giao thức có seed và cấu hình tường minh. Kết quả mô phỏng **chỉ áp dụng cho các kịch bản đã tạo**. Phần Berka là dòng tiền ra tài khoản ngân hàng, không phải dữ liệu chi tiêu hộ gia đình có phân loại.

## Mục tiêu và liên hệ chuẩn đầu ra

| Mục tiêu | Kết quả hướng tới | Chuẩn đầu ra | Minh chứng |
|---|---|---|---|
| Mô hình hóa quy trình và yêu cầu | Truy vết từ BR/UC tới sơ đồ, hiện thực và kiểm thử. | LO1 | Ma trận truy vết, đặc tả UC và test. |
| Xây dựng nguyên mẫu hỗ trợ quyết định | Hiển thị chi lũy kế, dự báo, giải thích cảnh báo, quyết định và đối chiếu. | LO2 | Mã ứng dụng, ảnh giao diện, API và test. |
| Đánh giá khả năng dự báo/cảnh báo | So sánh theo giao thức đã khóa và báo cả kết quả bất lợi. | LO2 | JSON trong artifacts/results và báo cáo kết quả. |
| Đề xuất vận hành/chuyển giao | Nêu trách nhiệm, rủi ro và KPI cần đo trước triển khai. | LO3 | Chương thiết kế và phần giới hạn. |

LO3 được thể hiện ở phần đề xuất; lợi ích chuyển đổi số, thay đổi hành vi và hiệu quả kinh tế chưa được đo.

## Đối tượng, phạm vi và sản phẩm

Đối tượng phần mềm là quy trình quản lý kỳ ngân sách, hạn mức có phiên bản, giao dịch, dự báo theo mốc, cảnh báo, quyết định, đóng kỳ, đối chiếu và truy vết. Nghiên cứu gồm dữ liệu mô phỏng cùng phép kiểm tra ngoại suy trên Berka. Nhập CSV, kết nối trực tiếp ngân hàng/ví, thông báo ngoài ứng dụng và đánh giá người dùng chưa nằm trong năng lực đã xác nhận.

Sản phẩm gồm mã ứng dụng, migration, kiểm thử, artifact JSON, sơ đồ có truy vết, tài liệu và bản báo cáo Word/Markdown. Thông tin hành chính còn TODO cho tới khi nhóm cung cấp dữ liệu đã xác nhận. Phụ lục không tính vào giới hạn 15–25 trang nội dung chính theo xác nhận của giảng viên.

## Phương pháp và bố cục

Nghiệp vụ được phân tích từ tài liệu và bộ quy tắc, mô hình bằng use case/luồng, sau đó truy vết tới hiện thực và kiểm thử. Nghiên cứu dùng bộ sinh có seed; dữ liệu được chia theo thời gian; validation dùng cho hiệu chuẩn/chọn ngưỡng và test chỉ chấm phương án đã khóa. So sánh cặp dùng cùng đơn vị, mốc và tập kiểm tra; khoảng tin cậy bootstrap và phân tích theo seed được báo riêng khi có.

Berka được xem là kiểm tra ngoại suy có giới hạn, chia theo năm lịch với sàn chi được xác định từ giai đoạn huấn luyện. Không dùng kết quả này để kết luận về hộ gia đình hoặc tự thay đổi quyết định mô hình đã khóa. Chương 1 phân tích bài toán/yêu cầu; Chương 2 mô hình hóa; Chương 3 trình bày thiết kế; Chương 4 mô tả hiện thực; Chương 5 đánh giá và giới hạn; cuối báo cáo tổng kết đóng góp và việc cần xác minh.