# Chương 2. Mô hình hóa chức năng và cấu trúc

Use case diagram và các sơ đồ hoạt động/tuần tự biểu diễn UC01–UC10 cùng các luồng nhập giao dịch, dự báo–cảnh báo–quyết định, và đóng kỳ. Domain model trình bày khái niệm nghiệp vụ; class diagram lấy lớp thật từ ORM, domain, schema và gói service/router. Services/routers là module có hàm, không được mô hình hóa thành lớp nghiệp vụ giả.

Nguồn `.puml`, ảnh kết xuất và truy vết từng phần tử lần lượt ở `docs/report/diagrams/`, `docs/report/figures/` và `docs/report/diagram_trace.md`. Đặc tả UC theo bảng mẫu nằm ở `sections/uc_specs.md`; UC không có đặc tả gốc được đánh dấu suy ra từ hiện thực.

## 2.1 Phạm vi tác nhân và use case

Tác nhân nghiệp vụ chính là chủ ngân sách đã đăng nhập. Use case tổ chức theo vòng đời kỳ: chuẩn bị hạn mức, ghi nhận khoản chi, theo dõi và dự báo, xử lý cảnh báo, đóng kỳ rồi tra cứu. Quan hệ include/extend chỉ giữ khi nguồn UC hoặc mã xác nhận; không thêm tác nhân độc lập để minh họa chức năng demo. Điều khiển demo được ghi chú là chỉ có khi cấu hình demo bật.

Sơ đồ use case phân biệt mục tiêu người dùng với bước nội bộ. Người dùng yêu cầu xem dự báo; hệ thống lấy giao dịch đủ điều kiện và phiên bản hạn mức rồi mới tính kết quả. Người dùng không gọi trực tiếp thành phần mô hình. Thao tác quyết định cảnh báo là mục tiêu riêng vì nó ghi trạng thái và có thể cần lý do, còn việc tạo forecast là một phần xử lý của hệ thống.

Đặc tả đầy đủ dùng cùng khung: mã/tên, mục đích, mô tả, tác nhân, tiền điều kiện, hậu điều kiện, luồng chính, luồng phụ và ngoại lệ. UC có tài liệu gốc được giữ theo nguồn; mục suy ra từ hiện thực chỉ nói điều mã và test hỗ trợ. Điều kiện trước/sau làm rõ trạng thái cần bảo toàn, chẳng hạn hạn mức mới không ghi đè bản cũ. Bảng đầy đủ ở phụ lục giúp phần thân dễ đọc mà vẫn giữ khả năng kiểm tra.

## 2.2 Luồng hoạt động nhập giao dịch

Luồng nhập bắt đầu từ dữ liệu người dùng và đi qua kiểm tra định dạng, quyền sở hữu, ngày giao dịch, thời điểm nhập và nghi trùng. Phát hiện nghi trùng là bước xác nhận chứ không phải từ chối mặc định: chủ ngân sách xem thông tin để quyết định có ghi tiếp hay không. Khi ghi, hệ thống tạo giao dịch có dấu thời gian nhập; chỉnh sửa sau đó tạo revision thay vì xóa dấu vết ban đầu.

Thời điểm nhập là yếu tố nghiệp vụ. Giao dịch có ngày giao dịch không sau mốc nhưng được nhập sau mốc không được làm thay đổi dự báo đã lập tại mốc đó. Sơ đồ biểu diễn `entered_at` song song với ngày nghiệp vụ, và test BR06 so sánh dự báo trước/sau khi thêm dữ liệu đến muộn. Rà soát khoản lớn theo BR16 là nhánh cần người dùng chú ý, không phải bằng chứng khoản đó sai.

## 2.3 Luồng dự báo, cảnh báo và quyết định

Khi đến một mốc, hệ thống lấy dữ liệu as-of, tổng hợp chi đã biết, lấy phiên bản hạn mức có hiệu lực và gọi pipeline dự báo. Dự báo gắn với kỳ, mốc và thời điểm tính để truy vết. Sau đó điều kiện ngưỡng theo cấu hình được áp dụng. Nếu chưa thỏa thì không tạo cảnh báo; nếu thỏa thì cảnh báo lưu giải thích để người dùng xem lại.

Trạng thái cảnh báo tách khỏi trạng thái quyết định. Người dùng có thể xác nhận, bác bỏ hoặc hoãn theo điều kiện đã định. Bác bỏ cần lý do; khi sửa dữ liệu hoặc hạn mức, hệ thống không sửa ngược cảnh báo đã phát sinh mà tạo lịch sử liên quan. Điều kiện phát lại được xử lý theo cấu hình, nhờ vậy lần chạy lại không tạo cảnh báo trùng nhưng thay đổi đủ điều kiện vẫn có thể được xét theo quy tắc.

## 2.4 Domain model và cấu trúc lớp

Domain model mô tả khái niệm như kỳ, giao dịch, hạn mức, dự báo, cảnh báo, quyết định và đối chiếu mà không gắn chúng với bảng SQL. Class diagram ở mức mã chỉ dùng lớp ORM, domain và schema thực có trong kiểm kê. Domain tập trung quy tắc thuần để kiểm tra độc lập; service điều phối truy vấn và giao dịch; router ánh xạ HTTP; schema kiểm tra dữ liệu vào/ra. Không tạo class giả cho module chỉ chứa hàm.

Các lớp domain có vai trò khác nhau: mô hình hóa số tiền và khoảng ngày, quy tắc ngưỡng, trạng thái cảnh báo, kết quả dự báo và đối chiếu. Bảng ORM giữ khóa, quan hệ, mặc định và ràng buộc SQLite. Schema API là hợp đồng qua biên ứng dụng, không phải bản sao domain. Danh sách thành phần và mô tả đúng theo docstring được sinh tại `docs/report/code_inventory.md`; lớp không có mô tả không được tự suy diễn.

## 2.5 Tương tác giữa giao diện và backend

Sequence diagram lần theo một yêu cầu qua giao diện JavaScript, router, service, domain và kho dữ liệu. Tên thông điệp phải ứng với hàm thật; phần chưa hiện thực được đánh dấu đề xuất. Mục đích là làm rõ nơi đặt quyết định nghiệp vụ và nơi lưu bằng chứng. Giao diện gửi dữ liệu và hiển thị; router xác thực hợp đồng; service xác định chủ sở hữu và điều phối; domain tính theo quy tắc; lớp dữ liệu thực thi truy vấn và ràng buộc.

Các luồng được mô hình hóa gồm tạo giao dịch, chạy dự báo, ra quyết định và đóng kỳ. Khi lỗi xảy ra, API trả mã và thông báo chung; log máy chủ giữ chi tiết kỹ thuật cần chẩn đoán. Giao diện xử lý lỗi bằng thông báo đọc được thay vì hiển thị stack trace. Sequence không thể hiện các tác vụ chưa có như nhập CSV hay tích hợp ngân hàng, trừ khi ghi nhãn đề xuất.

## 2.6 Cách đọc bộ sơ đồ

Sơ đồ hoạt động giải thích điều kiện và nhánh nghiệp vụ; sequence làm rõ thứ tự lời gọi; state diagram tập trung vòng đời; DFD phân biệt tiến trình, kho và luồng dữ liệu; class diagram gắn cấu trúc thực. ERD và data dictionary lấy từ metadata rồi đối chiếu migration. PlantUML nguồn được giữ cùng ảnh PNG để sửa được; `diagram_trace.md` là chỉ mục truy ngược từng phần tử về mã hoặc BR/UC.

Sơ đồ BPMN-style TO-BE thể hiện bàn giao giữa chủ ngân sách, giao diện và hệ thống. BPMN AS-IS lấy từ tài liệu cũ hoặc gắn rõ giả định ở phần không có chứng cứ. Gantt tách commit đã xảy ra khỏi roadmap đề xuất. Các quy ước này tránh biến hình minh họa thành bằng chứng cho quy trình hay tính năng chưa được xác nhận.
