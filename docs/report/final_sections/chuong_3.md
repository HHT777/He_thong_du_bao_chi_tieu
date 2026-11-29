# Chương 3. Thiết kế và hiện thực hệ thống thông tin

## 3.1. Phạm vi chức năng và chất lượng

Nguyên mẫu bao gồm quản lý kỳ và hạn mức, nhóm chi, giao dịch, tổng quan, dự báo theo mốc, cảnh báo, quyết định, đóng kỳ, đối chiếu và lịch sử. Các chức năng kết nối thành một vòng đời; không có module thu nhập hay kết nối ngân hàng trực tiếp. Quy tắc quan trọng là tiền lưu bằng số nguyên đồng, dữ liệu của mỗi người dùng được cô lập, thay đổi hạn mức/giao dịch/ quyết định để lại lịch sử, và dự báo quá khứ không dùng giao dịch nhập sau mốc. Người dùng có thể tra cứu lý do cảnh báo và hai định nghĩa vượt khi đối chiếu cuối kỳ.

## 3.2. Kiến trúc hệ thống

Giao diện HTML/JavaScript trình bày dữ liệu và nhận thao tác. API kiểm tra xác thực và hợp đồng dữ liệu. Service điều phối quyền sở hữu, phiên bản và giao dịch cơ sở dữ liệu; domain chứa quy tắc tính toán độc lập với web. SQLite lưu kỳ, hạn mức, giao dịch, dự báo và quyết định. Thành phần Machine Learning nhận đặc trưng đã tổng hợp và trả dự báo/ khoảng; service quyết định có phát cảnh báo theo chính sách đang được cấu hình. Các lớp này tách trách nhiệm để một dự báo có thể truy lại đầu vào, hạn mức và thời điểm.

![Kiến trúc tổng thể của hệ thống thông tin](docs/report/figures/17_kien_truc_phan_lop.png)

Kiến trúc này phù hợp nguyên mẫu một máy. Xác thực, lọc theo chủ sở hữu và trigger cơ sở dữ liệu là các kiểm soát đã hiện thực; khả năng chịu tải và bộ đếm đăng nhập nhất quán giữa nhiều tiến trình chưa được xác minh. Không dùng việc có Dockerfile làm bằng chứng hệ thống đã vận hành production.

## 3.3. Thiết kế dữ liệu và tính toàn vẹn

Mô hình dữ liệu có 10 thực thể: User sở hữu Budget Period và Category; Budget Period có Budget Limit theo phiên bản và Transaction; Transaction Revision giữ lịch sử sửa; Forecast gắn mốc/kỳ, Alert gắn dự báo, Decision lưu phản hồi, Period Reconciliation lưu kết quả đóng kỳ. Liên kết này cho phép đối chiếu một cảnh báo với dữ liệu hiệu lực khi nó được tạo, thay vì tính lại lịch sử bằng dữ liệu mới. Ba loại bản ghi Budget Limit, Transaction Revision và Decision chỉ được thêm mới; SQLite chặn sửa/xóa trực tiếp bằng trigger.

![Quan hệ dữ liệu nghiệp vụ](docs/report/figures/erd.png)

ERD diễn giải cấu trúc lưu trữ, còn quy tắc **ngày giao dịch và ngày nhập không sau mốc** bảo vệ ý nghĩa thời gian của dữ liệu dự báo. Một giao dịch có ngày giao dịch cũ nhưng nhập sau mốc chỉ thuộc ảnh chụp dữ liệu ở những lần chạy sau. Khi đóng kỳ, các dự báo đã lưu vẫn được giữ để phân tích sai số thật, không bị viết lại theo thông tin đến muộn.

## 3.4. Công nghệ và chức năng minh họa

| Thành phần | Vai trò trong nguyên mẫu | Giới hạn cần nhớ |
|---|---|---|
| FastAPI và SQLite | API xác thực, lưu nghiệp vụ và migration | Chưa đánh giá nhiều instance ghi đồng thời |
| HTML/JavaScript | Dashboard và các màn thao tác, không cần bước build | Chưa có nghiên cứu khả dụng với người dùng thật |
| scikit-learn, XGBoost | Huấn luyện/so sánh mô hình và dự báo | Chất lượng phụ thuộc dữ liệu/kịch bản |

Dashboard nối chi lũy kế, hạn mức, dự báo và khoảng bất định trong một ngữ cảnh. Đây là tác dụng **trình bày thông tin để quyết định**, chưa phải bằng chứng người dùng sẽ thay đổi hành vi. Ảnh dưới dùng dữ liệu mô phỏng để trình bày giao diện.

![Dashboard của nguyên mẫu — dữ liệu demo](docs/screenshots/stage_c_dashboard_1280.png)

Thẻ cảnh báo nêu căn cứ dự báo và giới hạn áp dụng; người dùng chọn phản hồi. Lịch sử quyết định và đối chiếu cuối kỳ giúp biết một cảnh báo từng được phát trong điều kiện nào. Ảnh minh họa không phải kết quả của một thử nghiệm với người dùng.

![Màn hình cảnh báo — dữ liệu demo](docs/screenshots/stage_c_alerts_1280.png)
