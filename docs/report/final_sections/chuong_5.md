# Chương 5. Đánh giá giá trị giải pháp và kết luận

## 5.1. Kiểm thử hệ thống

Kiểm thử nhanh kiểm tra quy tắc domain, cơ sở dữ liệu, API, quyền sở hữu, giao diện helper và truy vết. Trong lần dựng báo cáo gần nhất, **134 test nhanh Pass, 0 Fail; 29 test slow/e2e được loại khỏi nhóm nhanh**. Playwright E2E không chạy trong môi trường hiện tại vì tiến trình trình duyệt bị chặn; các ca đó phải ghi “chưa chạy”, không được lấy Pass từ XML của lần trước để khẳng định phiên bản hiện tại. Test bảo vệ tính bất biến của hạn mức/revision/quyết định, điều kiện thời gian của dự báo, quyền sở hữu và các luồng xử lý cảnh báo.

## 5.2. Giá trị cải tiến và giới hạn

Giá trị **đã kiểm tra về chức năng** là có thể đặt hạn mức theo phiên bản, tập trung giao dịch, xem chi lũy kế, phát dự báo theo mốc, xử lý cảnh báo có lý do và đối chiếu sau khi đóng kỳ. Giá trị **kỳ vọng nhưng chưa đo** là người dùng nhận biết nguy cơ sớm hơn, giảm thao tác tổng hợp hoặc giảm chi vượt. Muốn đánh giá các lợi ích đó cần thử nghiệm với người dùng, đo thời gian thao tác, mức hiểu cảnh báo, tỷ lệ phản hồi và kết quả kỳ ngân sách trên dữ liệu phù hợp.

Kiểm tra chuyển giao trên Berka dùng giao dịch **dòng tiền ra tài khoản ngân hàng Séc thập niên 1990**, không phải chi tiêu hộ gia đình có phân loại. Ở margin 0,05, WAPE ngày 20 của LR huấn luyện trên Berka là 0,308230; RF 0,275977 và XGBoost 0,277554. Chi phí k=3 tương ứng 0,907771; 0,760410; 0,742033. Khoảng tin cậy cặp theo tài khoản của RF−LR và XGBoost−LR cho cả WAPE và chi phí nằm dưới 0 ở phép đánh giá này. Đây là **giới hạn chuyển giao** đối với lựa chọn LR trên mô phỏng, không phải lý do tự đổi mô hình chủ động đã khóa. “Hạn mức” Berka là đại diện được dựng từ lịch sử, không phải ngân sách do khách hàng đặt.

## 5.3. Kết luận và hướng phát triển

Đồ án nối phân tích quy trình với hệ thống thông tin và nghiên cứu học máy: từ hai AS-IS giả thuyết, nhóm xác định khoảng cách, thiết kế TO-BE, hiện thực kiểm soát dữ liệu và đưa dự báo/cảnh báo vào một luồng quyết định có truy vết. Kết quả mô phỏng chỉ áp dụng cho các kịch bản đã tạo; kiểm tra Berka cho thấy cần thận trọng khi chuyển sang loại dữ liệu khác. Không có khảo sát hoặc thử nghiệm thực địa chứng minh tác động hành vi hay kinh tế.

Hướng phát triển là kiểm chứng AS-IS bằng người dùng, đánh giá khả năng hiểu cảnh báo, mở rộng dữ liệu thu nhập và số tiền khả dụng theo quyết định mới, cùng thử nghiệm chuyển giao trên dữ liệu ngân sách phù hợp. Mọi thay đổi mô hình hoặc chính sách cảnh báo cần thiết kế đánh giá trước khi chạy lại và giữ khả năng truy vết kết quả.
