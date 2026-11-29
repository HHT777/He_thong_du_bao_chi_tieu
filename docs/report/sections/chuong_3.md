# Chương 3. Thiết kế và giải pháp

## 3.1 Kiến trúc tổng thể và mô hình quyết định

Trình duyệt gọi FastAPI router; router xác thực hợp đồng HTTP và chuyển yêu cầu cho service; quy tắc thuần đặt trong domain; SQLAlchemy lưu dữ liệu vào SQLite. Lõi nghiên cứu cung cấp pipeline dự báo được service gọi. Sản phẩm dùng LR cùng chính sách cảnh báo theta theo quyết định đã khóa; xác suất vượt là thông tin bổ sung, không thay thế chính sách cảnh báo.

## 3.2 Lựa chọn công nghệ

| Công nghệ | Vai trò | Lý do phù hợp | Giới hạn được ghi nhận |
|---|---|---|---|
| FastAPI | API HTTP và tài liệu hợp đồng. | Tách router khỏi điều phối nghiệp vụ; hỗ trợ kiểm tra request/response. | Chưa đo tải production. |
| SQLite và SQLAlchemy | Lưu trữ, ràng buộc và truy vấn. | Dễ chạy cục bộ; migration đối chiếu được từ DB trống. | Chưa xác nhận nhiều tiến trình ghi đồng thời. |
| Alembic | Quản lý tiến hóa schema. | Có thể nâng cấp và kiểm tra revision từ DB mới. | Quản trị migration vẫn cần quy trình bàn giao. |
| HTML/JavaScript ES modules | Giao diện không có bước build. | Chạy trực tiếp cùng ứng dụng và có thể kiểm thử trình duyệt. | Chưa có đánh giá người dùng/ma trận thiết bị. |
| scikit-learn và XGBoost | Mô hình nghiên cứu và pipeline dự báo. | So sánh LR, RF, XGB trong giao thức đã khóa. | Kết quả phụ thuộc dữ liệu và phiên bản thư viện. |

Lựa chọn này phục vụ nguyên mẫu và tái lập trong phạm vi đồ án; không phải kết luận tối ưu cho triển khai nhiều người dùng.

## 3.3 Giao diện và chất lượng thông tin

Dashboard trình bày chi lũy kế, tỷ lệ dùng hạn mức, dự báo cuối kỳ và xác suất vượt nếu có; biểu đồ có bảng dữ liệu đi kèm. Thẻ cảnh báo nêu dự báo, hạn mức tại thời điểm phát, chênh lệch và thông tin giải thích. Các màn giao dịch, hạn mức, cảnh báo, đóng kỳ, truy vết và Lab nối các bước nghiệp vụ. Dữ liệu demo được gắn nhãn mô phỏng; số liệu nghiên cứu được lấy từ artifact, không tính lại trong trình duyệt.

## 3.4 Quy trình vận hành và trách nhiệm

Vòng đời vận hành gồm mở kỳ, đặt hạn mức, nhập và rà soát giao dịch, chạy dự báo ở mốc cấu hình, xem cảnh báo và quyết định, đóng kỳ rồi đối chiếu/truy vết. Chủ ngân sách nhập và rà soát dữ liệu, sau đó tự quyết định cách xử lý cảnh báo; hệ thống kiểm tra, tính toán và lưu dấu vết. Vai trò vận hành kỹ thuật cần được nhóm phân công khi bàn giao.

Các chỉ số có thể theo dõi gồm mức đầy đủ dữ liệu, dự báo được tạo đúng mốc, phản hồi cảnh báo và lỗi sinh dự báo. Chưa có số đo vận hành dài hạn; số liệu demo không được diễn giải như KPI của người dùng thật.

## 3.5 Luồng dữ liệu và thành phần dự báo

Yêu cầu dự báo xác định người dùng và kỳ; truy vấn giao dịch thỏa cả ngày giao dịch lẫn thời điểm nhập; tổng hợp chi đã biết; chọn phiên bản hạn mức; dựng đặc trưng; gọi mô hình active; tính khoảng dự báo và điều kiện cảnh báo; cuối cùng lưu kết quả để tra cứu. Khóa kỳ, mốc và dữ liệu as-of giúp truy ngược đầu vào. Giao dịch nhập sau mốc không được đưa vào dự báo quá khứ.

Mô hình được đánh giá trong kho mã không đồng nghĩa sản phẩm tự huấn luyện lại khi chạy. Artifact active mô tả mô hình, chính sách và giới hạn; thay đổi mô hình cần quyết định có phiên bản và thực nghiệm mới. Khoảng dự báo phản ánh bất định của tổng chi; cảnh báo là hành động dựa trên ngưỡng cấu hình. Hai khái niệm liên quan nhưng không thay thế nhau.

## 3.6 Thiết kế cơ sở dữ liệu và toàn vẹn

Lược đồ gồm 10 bảng nghiệp vụ, được sinh từ metadata ORM và đối chiếu với SQLite sau migration. Quan hệ người sở hữu giúp truy vấn ràng buộc theo user_id. Từ điển dữ liệu nêu kiểu, ràng buộc, mặc định, NULL và diễn giải dựa trên mã. Các bảng hạn mức, revision giao dịch và quyết định chỉ-thêm-dòng; service từ chối thao tác vi phạm và trigger SQLite chặn UPDATE/DELETE cả khi ghi trực tiếp.

Migration là nguồn triển khai schema; metadata ORM là nguồn tài liệu. Kiểm thử tạo DB rỗng, chạy upgrade, xác nhận bảng/cột/trigger rồi downgrade và upgrade lại. Ứng dụng kiểm tra revision trước phục vụ yêu cầu và không tự tạo bảng bằng create_all.

## 3.7 Chuyển giao, tích hợp và bảo mật

Đường chạy phát triển tạo môi trường ảo, cài phụ thuộc và gọi tác vụ qua scripts/tasks.py. Lệnh run nâng cấp DB trước khi khởi động; nếu khởi động trực tiếp với DB chưa ở head, ứng dụng dừng và chỉ hướng dẫn migration. Chức năng demo bật riêng bằng cấu hình, mang nhãn dữ liệu mô phỏng và không đại diện cho kết quả nghiên cứu.

REST API và pipeline dự báo là tích hợp hiện thực. Nhập CSV, kết nối ngân hàng/ví và thông báo ngoài ứng dụng chưa hiện thực. Kiểm soát hiện có gồm xác thực, truy vấn theo chủ sở hữu, không lưu bí mật trong kho mã, giảm dữ liệu nhạy cảm trong log và giới hạn route demo theo cấu hình. Bộ đếm đăng nhập còn theo tiến trình nên chưa chứng minh giới hạn nhất quán khi chạy nhiều instance; Docker daemon và triển khai production cũng chưa được xác nhận.

Chưa có đánh giá pháp lý hay đánh giá tác động dữ liệu cá nhân. Trước triển khai thực tế cần xác định mục đích, thời hạn lưu, quyền truy cập nội bộ, sao lưu và quy trình ứng phó sự cố. Các nội dung này là yêu cầu bàn giao/đề xuất, không phải năng lực đã đo.