# Chương 1. Phân tích yêu cầu hệ thống

## 1.1 Bài toán và phạm vi nghiệp vụ

Đề tài xem xét việc theo dõi ngân sách theo kỳ tháng: người dùng thiết lập hạn mức, ghi nhận giao dịch, quan sát chi lũy kế và nhận thông tin về nguy cơ vượt trước khi kỳ kết thúc. Hệ thống hỗ trợ người dùng xem xét và ra quyết định; không tự kiểm soát hoặc cắt khoản chi. Phần mềm cũng không đo tác động của việc sử dụng hệ thống lên hành vi hay kết quả tài chính.

## 1.2 Cơ sở khái niệm và phương pháp phân tích

Phân tích yêu cầu kết hợp mô tả quy trình, use case, quy tắc nghiệp vụ và truy vết tới thành phần hiện thực cùng kiểm thử. UML biểu diễn mục tiêu, luồng, trạng thái và cấu trúc [1]; BPMN cung cấp ký hiệu mô hình hóa quy trình [2]. Các sơ đồ của đồ án là mô hình mô tả, không phải bằng chứng rằng quy trình được thực thi bởi bộ máy BPMN.

Trong phần nghiên cứu, WAPE mô tả sai số tuyệt đối tổng hợp theo tổng giá trị thực [3]; Brier score đo sai số của dự báo xác suất nhị phân [4]; ECE tóm tắt hiệu chuẩn theo các nhóm xác suất và phụ thuộc cách chia nhóm [7]. Khoảng dự báo conformal được hiệu chuẩn từ phần dư validation [8]. Các chỉ số này mô tả tập dữ liệu đã đánh giá, không bảo đảm hiệu quả ở nhóm hoặc môi trường khác.

## 1.3 Hiện trạng và quy trình đề xuất

| Khía cạnh | Hiện trạng (AS-IS, giả định từ tài liệu) | Quy trình đề xuất (TO-BE) |
|---|---|---|
| Ghi nhận | Người dùng tự ghi khoản chi; thời điểm cập nhật có thể không đều. Chưa khảo sát để xác nhận giả định này. | Ghi giao dịch cùng ngày phát sinh và thời điểm nhập riêng. |
| Theo dõi | Cộng tổng và so hạn mức khi người dùng tự kiểm tra. | Hiển thị chi lũy kế, hạn mức có hiệu lực và dự báo tại các mốc. |
| Xử lý nguy cơ | Có thể chỉ nhận ra vượt sau khi kỳ kết thúc. | Cảnh báo có giải thích; chủ ngân sách chọn xác nhận, bác bỏ có lý do hoặc hoãn. |
| Kết thúc kỳ | Đối chiếu thủ công, khó nối lại dự báo và hành động trước đó. | Đóng kỳ, so kết quả thực tế với dự báo/cảnh báo đã lưu và truy vết lịch sử. |

Luồng TO-BE là mở kỳ → đặt hạn mức → nhập và rà soát giao dịch → xem dự báo/cảnh báo → ghi quyết định → đóng kỳ → đối chiếu và truy vết. Giao dịch nhập muộn không được đưa ngược vào dự báo tại mốc cũ. Mô tả AS-IS vẫn là giả định chưa được khảo sát thực địa.

## 1.4 Bên liên quan và yêu cầu chức năng

| Bên liên quan | Mối quan tâm | Vai trò trong phạm vi đồ án |
|---|---|---|
| Chủ ngân sách | Theo dõi khoản chi, xem căn cứ cảnh báo, quyết định xử lý. | Tác nhân nghiệp vụ chính và người chịu trách nhiệm dữ liệu nhập. |
| Hệ thống | Kiểm tra dữ liệu, tính dự báo, phát cảnh báo, bảo toàn lịch sử. | Tự động hóa các bước theo quy tắc; không thay quyết định người dùng. |
| Người vận hành kỹ thuật | Migration, cấu hình, sao lưu và chẩn đoán. | Vai trò bàn giao đề xuất; chưa được đánh giá trong tổ chức thật. |

Các yêu cầu chức năng được tổ chức theo vòng đời: quản lý kỳ và hạn mức; ghi, sửa và rà soát giao dịch; quản lý nhóm chi; xem tổng quan và dự báo; xử lý cảnh báo; đóng kỳ, đối chiếu và xem lịch sử. Đặc tả luồng chính, thay thế và ngoại lệ của UC01–UC10 nằm ở phụ lục; các mã nghiệp vụ được ánh xạ tới hiện thực và kiểm thử trong ma trận truy vết.

## 1.5 Yêu cầu phi chức năng và tiêu chí chất lượng

| Mã | Yêu cầu | Cách kiểm chứng trong phạm vi hiện có |
|---|---|---|
| NFR-01 | Chỉ chủ sở hữu được truy cập dữ liệu; truy cập chéo không tiết lộ tài nguyên. | Kiểm thử quyền sở hữu ở domain/API. |
| NFR-02 | Tiền lưu trong DB/API bằng số nguyên đồng; lịch sử hạn mức, revision và quyết định không bị ghi đè. | Ràng buộc, migration và trigger SQLite. |
| NFR-03 | Dự báo tại mốc chỉ dùng giao dịch có ngày giao dịch và ngày nhập không sau mốc. | Kiểm thử BR06 ở domain, API và fixture. |
| NFR-04 | Kết quả nghiên cứu có cấu hình, seed, phiên bản thư viện và nguồn JSON. | Đối chiếu artifact và công cụ sinh số liệu. |
| NFR-05 | Lỗi API không lộ chi tiết nội bộ; hướng dẫn chạy được trên Windows. | Kiểm thử API và lệnh dự án; không thay thế đánh giá production. |

Các kiểm thử tự động chứng minh hành vi trong điều kiện chạy được, nhưng chưa tương đương kiểm thử tải qua mạng, đánh giá khả năng tiếp cận có người dùng hay vận hành nhiều instance.

## 1.6 Quy tắc nghiệp vụ và điểm cần kiểm soát

Bộ BR01–BR19 quy định phạm vi kỳ và chủ sở hữu, hạn mức có phiên bản, dữ liệu as-of, cảnh báo, quyết định, rà soát và đối chiếu. Các điểm rủi ro cao gồm BR06 loại giao dịch nhập sau mốc; BR07 giữ revision và không viết lại cảnh báo; BR11–BR15 điều khiển điều kiện và vòng đời cảnh báo; BR17 yêu cầu lý do khi sửa sau đóng kỳ; BR18 giữ riêng hai định nghĩa vượt; BR19 cô lập theo người dùng.

BR08, BR09, BR11, BR13, BR16 và BR18 mang trạng thái đề xuất/cần chốt trong tài liệu quy tắc; ứng dụng sử dụng cấu hình đã khóa cho phạm vi đồ án. Danh sách điều kiện và kiểm thử tương ứng tiếp tục được quản lý ở nguồn quy tắc và ma trận truy vết để tránh tạo bản sao dễ sai khác.
