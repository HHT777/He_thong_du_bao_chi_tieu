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
