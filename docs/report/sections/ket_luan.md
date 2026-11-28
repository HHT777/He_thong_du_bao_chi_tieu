# Kết luận và hướng phát triển

Đồ án đã xây dựng nguyên mẫu quản lý ngân sách có luồng dữ liệu từ kỳ và giao dịch tới dự báo, cảnh báo, quyết định, đóng kỳ và truy vết; phần nghiên cứu đánh giá các phương pháp trên bộ dữ liệu mô phỏng và một nguồn ngân hàng công khai. Kết luận được giới hạn bởi giao thức, dữ liệu và khoảng tin cậy đã báo cáo.

Hướng phát triển **đề xuất (chưa hiện thực)**: đánh giá với người dùng có đồng thuận; mở rộng bộ kiểm thử dữ liệu; xác thực quy trình AS-IS; cân nhắc tích hợp nhập liệu có kiểm soát; đo KPI vận hành trong thử nghiệm; và xem xét lại mô hình chỉ theo quyết định mới, trước khi chạy thực nghiệm mới.

Đóng góp của đồ án là nối yêu cầu nghiệp vụ với kiểm soát dữ liệu, lịch sử bất biến, pipeline dự báo có thể tái lập và giao diện xem xét cảnh báo. Các quyết định mô hình/chính sách được khóa trước khi đánh giá; kết quả trái kỳ vọng được giữ nguyên và diễn giải theo bằng chứng. Kết luận phù hợp là nguyên mẫu được kiểm tra theo các luồng và môi trường đã mô tả, không phải giải pháp đã chứng minh hiệu quả ngoài thực tế.

Hướng tiếp theo là hoàn tất thông tin hành chính và trích dẫn, chạy các cổng chưa xác nhận trên môi trường triển khai, đánh giá với người dùng theo quy trình phù hợp, và chỉ xem xét thay đổi mô hình sau quyết định mới cùng dữ liệu/thiết kế được đăng ký trước. Tích hợp ngân hàng, triển khai nhiều instance, giám sát dài hạn và đo tác động kinh tế tiếp tục là đề xuất chứ chưa phải năng lực hiện có.
