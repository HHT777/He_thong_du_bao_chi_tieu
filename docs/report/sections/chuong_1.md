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

## 1.7 Cơ sở lý thuyết và cách dùng trong đề tài

UML được dùng để mô tả tương tác, luồng hoạt động, trạng thái và cấu trúc. Sơ đồ không thay thế đặc tả bằng chữ: mỗi thành phần quan trọng được gắn nguồn trong `docs/report/diagram_trace.md`. Các service và router được vẽ như module vì mã hiện thực chúng bằng hàm; sơ đồ lớp chỉ dùng lớp ORM, domain và schema thực có. BPMN-style diễn đạt công việc theo làn, không tuyên bố đây là mô hình được kiểm định bằng một bộ máy thực thi.

Dự báo là phép ước lượng tổng chi cuối kỳ từ dữ liệu quan sát đến một mốc. Tại mốc d, hệ thống tạo tập giao dịch đủ điều kiện theo cả ngày giao dịch và ngày nhập. Chỉ dùng ngày giao dịch sẽ đưa khoản nhập trễ ngược về quá khứ; BR06 cấm việc đó. Đặc trưng và bộ chia tập phải bảo toàn điều kiện này, nên tính đúng phụ thuộc cả pipeline dữ liệu chứ không chỉ bộ ước lượng.

WAPE biểu diễn tổng sai số tuyệt đối tương đối trên tổng giá trị thực. Chỉ số phù hợp để mô tả sai số tổng hợp nhưng có thể che khuất sai số lớn ở một nhóm nhỏ. Vì thế báo cáo không diễn giải WAPE như độ chính xác cho từng tài khoản và đọc cùng MAE, chi phí cảnh báo, độ phủ cùng khoảng bất định. Brier score tính sai số bình phương của xác suất nhị phân; ECE gom dự báo thành nhóm để tóm tắt chênh lệch xác suất ước lượng và tần suất quan sát. ECE phụ thuộc cách chia nhóm và không chứng minh hiệu chuẩn ở mọi phân khúc.

Conformal tạo biên dự báo từ phân vị sai số validation. Bản chuẩn hóa điều chỉnh thang sai số theo mức dự báo để xem liệu độ phủ ở vùng chi cao có cải thiện hay không. Đây là phép đánh giá đã khóa, không bảo đảm mọi phân nhóm đều đạt độ phủ danh nghĩa. Việc dùng validation để fit thang sai số và chọn phân vị là giới hạn cần nêu; test không được dùng để chỉnh khoảng.

## 1.8 Hiện trạng nghiệp vụ và vấn đề cần giải quyết

Quy trình thủ công giả định người quản lý tự ghi nhận khoản thu chi, cộng dồn và so với hạn mức khi có thời gian. Khi cập nhật bị trễ hoặc không đều, tổng đang theo dõi có thể không phản ánh đầy đủ giao dịch đã xảy ra. Một lần so sánh cuối tháng chỉ phát hiện kết quả sau khi phần lớn cơ hội điều chỉnh đã qua. Đây là mô tả AS-IS rút ra từ tài liệu gốc và được đánh dấu giả định; nhóm chưa thực hiện khảo sát hay phỏng vấn để xác nhận tần suất của hành vi đó.

Quy trình đề xuất đưa thời điểm nhập thành dữ liệu riêng, hiển thị số liệu tích lũy và dự báo tại mốc, rồi lưu quyết định cùng lý do. Nó tạo chuỗi bằng chứng để người dùng kiểm tra khoản nào đã được tính, dự báo nào đã phát sinh, phiên bản hạn mức nào có hiệu lực và cảnh báo được xử lý ra sao. Hệ thống không tự thay người dùng quyết định cắt giảm khoản chi.

## 1.9 Yêu cầu và tiêu chí chất lượng

Yêu cầu chức năng được nhóm thành ghi nhận và sửa giao dịch, thiết lập hạn mức, xem tổng quan, xử lý cảnh báo, rà soát khoản bất thường, đóng kỳ và truy vết. Các luồng chính, phụ, ngoại lệ nằm trong đặc tả use case; ánh xạ test cụ thể ở `docs/report/test_cases.yaml`. Phần này không xem một endpoint tồn tại là bằng chứng yêu cầu đã được đáp ứng: trạng thái phải gắn với test chạy được hoặc ghi chưa tự động hóa.

Yêu cầu phi chức năng gồm cô lập theo chủ sở hữu, bất biến lịch sử, chống rò rỉ tương lai, xử lý lỗi không tiết lộ stack trace, giới hạn kích thước request, tái lập và vận hành trên Windows. Tiền được lưu bằng số nguyên đồng; phép tính thống kê có thể dùng số thực nhưng cần làm tròn/định dạng ở ranh giới hiển thị. Đường dẫn hướng dẫn là tương đối để clone ở thư mục khác.

Các yêu cầu chất lượng được kiểm tra ở nhiều lớp. Hàm domain thuần cho phép kiểm tra quy tắc độc lập web; trigger cơ sở dữ liệu ngăn đường ghi trực tiếp vi phạm bảng chỉ-thêm-dòng; test API kiểm tra xác thực và quyền sở hữu; test trình duyệt xem luồng giao diện. Đây là các mức bổ trợ: test trong tiến trình không thay cho đo tải qua mạng hoặc kiểm thử vận hành ở môi trường sản xuất.

## 1.10 Quy tắc nghiệp vụ và chức năng phức tạp

Bộ quy tắc BR xác định quyền sở hữu, tính hợp lệ, cách giữ lịch sử và cách tính cảnh báo. BR06 bảo đảm as-of; quy tắc hạn mức và quyết định tạo phiên bản/bản ghi mới; BR11–BR15 điều khiển ngưỡng và xử lý cảnh báo; BR18 giữ riêng hai định nghĩa vượt; BR19 yêu cầu cô lập tài nguyên. Danh sách đầy đủ, điều kiện và mã test nằm ở `docs/rules/BR.md` và `docs/traceability.md` để phần tóm tắt này không thay thế nguồn chuẩn.

Chức năng phức tạp nhất nằm ở sự phối hợp giữa dữ liệu theo thời gian và hành động có hậu quả. Mỗi dự báo phải chụp đúng tập dữ liệu tại mốc và đúng phiên bản hạn mức. Cảnh báo phải giải thích căn cứ, tránh tạo bản trùng khi chạy lại, cho phép xác nhận/bác bỏ/hoãn theo quy tắc, và giữ nguyên lịch sử khi giao dịch được điều chỉnh. Đóng kỳ cần đối chiếu dự báo đã lưu với thực tế mà không viết lại dự báo cũ. Các trường hợp này được kiểm tra theo luồng thay vì chỉ kiểm tra phản hồi HTTP đơn lẻ.
