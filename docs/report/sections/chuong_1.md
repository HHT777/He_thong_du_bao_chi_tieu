# Chương 1. Phân tích yêu cầu

## 1.1 Mục đích, phạm vi và bài toán

Hệ thống quản lý kỳ ngân sách theo tháng, hạn mức có phiên bản, giao dịch và thời điểm nhập, dự báo ở các mốc, cảnh báo có giải thích, quyết định người dùng, đóng kỳ và truy vết. Mục tiêu là hỗ trợ theo dõi và ra quyết định; nghiên cứu không đo thay đổi hành vi, hiệu quả kinh tế hay hiệu quả trên hộ thực tế.

## 1.2 Cơ sở lý thuyết và công việc liên quan

Mô hình hóa quy trình giúp xác định vai trò, luồng dữ liệu và điểm kiểm soát. UML dùng để mô tả use case, trạng thái, tương tác và cấu trúc; BPMN-style biểu diễn công việc theo làn. WAPE tổng hợp sai số tuyệt đối có trọng số theo tổng thực tế; Brier score đánh giá xác suất nhị phân; ECE mô tả sai lệch hiệu chuẩn theo nhóm xác suất. Khoảng conformal tạo khoảng dự báo từ phân vị phần dư hiệu chuẩn. Các khái niệm này được dùng như công cụ mô tả và đánh giá, không bảo đảm kết quả trên môi trường khác.

## 1.3 Hiện trạng và quy trình đề xuất

AS-IS trong tài liệu gốc giả định người quản lý tự dự tính thu nhập, chia hạn mức bằng sổ tay/bảng tính/ứng dụng ngân hàng hoặc ví, ghi khoản chi khi nhớ hoặc có thông báo, rồi định kỳ cộng tổng. Khả năng phát hiện vượt phụ thuộc tần suất tự kiểm tra. Mô tả chưa được xác thực bằng khảo sát hay phỏng vấn.

TO-BE: mở kỳ và đặt hạn mức → nhập giao dịch → dự báo tại mốc → cảnh báo khi điều kiện đạt → người dùng quyết định → đóng kỳ → đối chiếu và truy vết. Ranh giới người–quy trình–công nghệ thể hiện trong sơ đồ BPMN-style và DFD tại `docs/report/diagrams/`.

## 1.4 Yêu cầu chức năng

Mười use case bao gồm đặt hạn mức, ghi/sửa giao dịch, quản lý nhóm chi, xem tổng quan/dự báo, xử lý cảnh báo, rà soát giao dịch, đóng kỳ/đối chiếu và xem lịch sử. Ma trận yêu cầu–use case nằm trong `docs/rules/UC.md`; test tham chiếu ở `docs/report/test_cases.yaml`.

## 1.5 Yêu cầu phi chức năng

Ứng dụng cần cô lập dữ liệu theo chủ sở hữu, ghi tiền bằng số nguyên VND, bảo toàn lịch sử bất biến ở các bảng chỉ-thêm-dòng, không dùng dữ liệu nhập sau ngày mốc cho dự báo quá khứ, và cung cấp khả năng tái lập kết quả. Các phép đo cục bộ chỉ được mô tả theo môi trường và cách đo thực tế.

## 1.6 Quy tắc và chức năng phức tạp

Mười chín quy tắc BR01–BR19 được định nghĩa trong `docs/rules/BR.md`. Luồng phức tạp tập trung ở dự báo theo mốc, kiểm tra as-of, ngưỡng cảnh báo, điều kiện phát lại, quyết định có lý do, phiên bản hạn mức và đối chiếu hai định nghĩa “vượt”. Ma trận quy tắc–mã–test là `docs/traceability.md`.
