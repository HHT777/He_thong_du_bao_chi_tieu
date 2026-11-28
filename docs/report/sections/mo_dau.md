# Mở đầu

## Bối cảnh và lý do chọn đề tài

Quản lý ngân sách cá nhân thường cần kết hợp xác định hạn mức, ghi nhận giao dịch, theo dõi khoản đã chi và quyết định khi có nguy cơ vượt mức. Khi dữ liệu phân tán giữa ghi chép thủ công và ứng dụng, việc nhận ra xu hướng chi vượt có thể phụ thuộc vào tần suất người dùng tự kiểm tra. Mô tả quy trình hiện tại trong tài liệu gốc được ghi là giả thuyết, chưa được khảo sát thực địa.

Đề tài được chọn để vận dụng phân tích quy trình và xây dựng một nguyên mẫu hệ thống thông tin hỗ trợ vận hành, đồng thời đánh giá dự báo tổng chi trên dữ liệu mô phỏng. Kết quả mô phỏng **chỉ áp dụng cho các kịch bản đã tạo**.

## Mục tiêu theo chuẩn đầu ra

- **LO1:** mô tả quy trình vận hành, chuyển giao và tích hợp hệ thống thông tin.
- **LO2:** vận dụng dashboard, dữ liệu và dự báo để hỗ trợ quyết định.
- **LO3:** đề xuất cách phát triển và quản lý vận hành; lợi ích chuyển đổi số mới là kỳ vọng cần đo, chưa được đo trong nghiên cứu này.

## Phạm vi và phương pháp

Sản phẩm là ứng dụng web FastAPI, SQLite và JavaScript thuần; nghiên cứu gồm dự báo/cảnh báo trên các kịch bản mô phỏng và kiểm chứng ngoại suy bằng dữ liệu dòng tiền ra tài khoản ngân hàng Berka. Berka không phải dữ liệu chi tiêu hộ gia đình có phân loại. Phương pháp gồm phân tích tài liệu, mô hình hóa nghiệp vụ, phát triển nguyên mẫu, kiểm thử tự động và so sánh mô hình theo giao thức đã khóa.

## Bố cục

Chương 1 nêu bài toán và yêu cầu; Chương 2 mô hình hóa; Chương 3 trình bày giải pháp và vận hành; Chương 4 mô tả hiện thực; Chương 5 đánh giá và giới hạn. Phụ lục chứa đặc tả chi tiết, từ điển dữ liệu, test case và API; theo xác nhận của giảng viên, phụ lục không tính vào giới hạn 15–25 trang nội dung chính.

## Phương pháp thực hiện

Đồ án kết hợp phân tích nghiệp vụ, thiết kế phần mềm và thực nghiệm dự báo. Phần nghiệp vụ bắt đầu từ bộ quy tắc BR và use case, sau đó lần theo chúng tới router, service, domain, lược đồ dữ liệu và kiểm thử. Phần này trả lời câu hỏi hệ thống cần bảo vệ dữ liệu và ghi nhận quyết định như thế nào; không dùng kết quả mô hình để suy ngược yêu cầu.

Phần nghiên cứu dùng bộ sinh có seed và cấu hình tường minh. Dữ liệu được chia theo thời gian thành train, validation và test; validation dành cho hiệu chuẩn/chọn ngưỡng, còn test chỉ dùng để chấm phương án đã khóa. Các kịch bản mô phỏng chạy theo lưới đã định, có checkpoint để tiếp tục. So sánh cặp giữ cùng seed, hộ, mốc và tập test để tránh nhầm khác biệt tập dữ liệu với khác biệt thuật toán. Kết quả báo riêng trung bình, độ phân tán, CI bootstrap theo hộ và, khi có, phân tích bootstrap theo seed.

Berka được xử lý như phép kiểm tra ngoại suy có giới hạn. Chia tập theo năm lịch và đặt sàn chi từ giai đoạn huấn luyện trước khi xem kết quả. Kết quả chỉ mô tả những tài khoản, năm và phép đo đã chạy; không dùng nó để khẳng định hiệu quả cho hộ gia đình hay thay quyết định mô hình đã khóa. Các quyết định trước khi xem kết quả được lưu trong `docs/decisions/`; sai khác lịch sử giữ ở `docs/audit/INCONSISTENCIES.md`.

## Phạm vi và sản phẩm bàn giao

Phạm vi phần mềm gồm tài khoản, kỳ ngân sách, hạn mức có phiên bản, giao dịch, dự báo theo mốc, cảnh báo, quyết định, đóng kỳ, đối chiếu và truy vết. Phạm vi nghiên cứu gồm dự báo tổng chi cuối tháng và đánh giá cảnh báo trong mô phỏng cùng phép thử Berka. Nhập CSV hoặc kết nối trực tiếp ngân hàng/ví chưa hiện thực; không đưa các chức năng đó vào tuyên bố bàn giao.

Sản phẩm bàn giao là mã nguồn, migration, test, JSON kết quả, sơ đồ có truy vết, bản Word nháp và slide. Bản Word còn placeholder cá nhân và tham khảo chưa xác minh nên chưa phải bản nộp cuối. Tệp được sinh không thay thế bước rà soát của nhóm: cần xác nhận dữ liệu hành chính, nguồn trích dẫn, mục lục và sự phù hợp với yêu cầu lớp học.
