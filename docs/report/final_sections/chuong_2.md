# Chương 2. Đề xuất giải pháp và cải tiến quy trình nghiệp vụ

## 2.1. Nguyên tắc cải tiến

Giải pháp đặt một kỳ ngân sách, hạn mức có phiên bản và giao dịch của chủ ngân sách trong cùng hệ thống. Tổng chi được tính từ giao dịch đã ghi; dự báo sử dụng dữ liệu **đã có tại mốc**; cảnh báo cho người dùng một lý do để xem xét, còn hành động cuối cùng do người dùng quyết định. Cách tổ chức này nối P1–P4 của Chương 1 thành một luồng có thể kiểm tra. Nó không tự động chứng minh giảm chi vượt hoặc tiết kiệm thời gian ngoài thực tế.

## 2.2. TO-BE: lập kế hoạch và phân bổ ngân sách

Người dùng mở kỳ, đặt hạn mức tổng và tùy chọn hạn mức nhóm. Hệ thống kiểm tra kỳ, chủ sở hữu và giá trị hợp lệ; thay đổi hạn mức tạo **phiên bản mới**, nên dự báo/cảnh báo trước đó vẫn truy được hạn mức tại thời điểm phát. Nếu tổng phân bổ nhóm cần chú ý, giao diện đưa nhắc nhở để người dùng xem lại thay vì tự thay đổi kế hoạch. Đầu ra là hạn mức hiệu lực và lịch sử điều chỉnh.

![Quy trình TO-BE thiết lập và điều chỉnh hạn mức](docs/report/final_figures/03_tobe_ke_hoach.png)

Sáu hoạt động được đề xuất trong báo cáo đề tài ban đầu không có cùng trạng thái. Thiết lập ngân sách theo kỳ và hạn mức nhóm đã thành chức năng của nguyên mẫu. Lịch sử kỳ/giao dịch có thể xem để tham khảo, nhưng chưa chứng minh có báo cáo chuyên biệt hỗ trợ **quyết định phân bổ**. Nhập/quản lý thu nhập và so tổng phân bổ với tiền khả dụng chưa được hiện thực; chúng chỉ nằm ở phạm vi phát triển sau. Như vậy, TO-BE này cải thiện kiểm soát hạn mức mà không tự nhận đã giải quyết toàn bộ bài toán lập kế hoạch nguồn tiền.

## 2.3. TO-BE: ghi nhận và kiểm soát chi tiêu

Người dùng ghi ngày, số tiền và nhóm chi. Trước khi lưu, hệ thống kiểm tra dữ liệu và trường hợp nghi trùng; người dùng quyết định có xác nhận ghi hay không. Giao dịch có thể được sửa/xóa mềm qua revision, trong khi bản ghi lịch sử và cảnh báo đã phát không bị viết lại. Giao dịch vượt ngưỡng rà soát được gắn nhắc để xem xét, không bị kết luận tự động là sai. Chi lũy kế và tình trạng hạn mức được cập nhật từ dữ liệu đã ghi.

Tại các ngày 10, 15, 20 và 25, dự báo chỉ dùng giao dịch có cả ngày giao dịch **và ngày nhập** không sau mốc. Dự báo cuối kỳ được so với ngưỡng cảnh báo dựa trên hạn mức hiệu lực; người dùng xem giá trị dự báo, khoảng bất định, chênh lệch và giải thích. Người dùng xác nhận, hoãn hoặc bác bỏ; bác bỏ phải có lý do. Cuối kỳ, hệ thống đối chiếu thực tế với cả hạn mức cuối kỳ lẫn hạn mức tại thời điểm cảnh báo, rồi lưu phân loại đúng sớm, báo sai và bỏ sót.

![Quy trình TO-BE ghi nhận, dự báo và xử lý nguy cơ](docs/report/final_figures/04_tobe_kiem_soat.png)

Tám hoạt động trong đề tài cũ được kế thừa có chọn lọc: phân nhóm, lịch sử giao dịch, tổng hợp/đối chiếu, tình trạng ngân sách, dự báo và cảnh báo đã có. Ghi nhận **khoản thu** chưa được xác nhận như chức năng; nguyên mẫu tập trung dòng chi. Các nghiệp vụ mới so với bản đề xuất gồm xác nhận nghi trùng, nhập muộn có kiểm soát thời điểm, hạn mức và giao dịch có phiên bản, quyết định cảnh báo, đóng kỳ và truy vết. Sơ đồ thể hiện trách nhiệm người dùng ở các điểm xác nhận thay vì mô tả hệ thống tự phán quyết.

## 2.4. Điểm quyết định và ngoại lệ

Quy trình chi tiết về dự báo–cảnh báo làm rõ một chỗ dễ nhầm: **dự báo cao** là tín hiệu tính toán, còn **cảnh báo được phát** còn phụ thuộc ngưỡng, trạng thái cảnh báo mở và điều kiện phát lại. Nếu cảnh báo đã được xử lý, dự báo tăng hoặc hạn mức đổi, hệ thống kiểm tra điều kiện phát lại theo cấu hình. Bác bỏ thiếu lý do bị từ chối; điều chỉnh hạn mức tạo bản mới. Sau khi đóng kỳ, sửa giao dịch cần lý do và không làm biến mất lịch sử cảnh báo.

![Luồng dự báo, cảnh báo và quyết định](docs/report/figures/03_activity_du_bao_canh_bao_quyet_dinh.png)

Luồng đóng kỳ–đối chiếu là điểm học hỏi cho kỳ sau: sai số được tính cho từng dự báo tại mốc, và việc “vượt” được giữ theo hai định nghĩa để tránh thay đổi cách đánh giá sau khi đã thấy kết quả. Đây là giá trị **truy vết và kiểm chứng**, chưa phải bằng chứng rằng người dùng đã thay đổi hành vi.

![Luồng đóng kỳ và đối chiếu](docs/report/figures/04_activity_dong_ky_doi_chieu.png)

## 2.5. Gap Analysis và ECRS

| Nguyên tắc | Thao tác AS-IS | Cải tiến TO-BE | Giá trị có thể kiểm chứng |
|---|---|---|---|
| Eliminate | Cộng lại tổng chi bằng tay mỗi lần xem | Tính từ giao dịch đã lưu | Tổng chi hiển thị nhất quán với dữ liệu đã ghi |
| Combine | Xem giao dịch, hạn mức và dự báo ở nhiều chỗ | Dashboard nối ba thông tin | Người dùng xem cùng ngữ cảnh khi quyết định |
| Rearrange | Chỉ xem vượt sau khi kỳ kết thúc | Dự báo/cảnh báo ở mốc trong kỳ | Có cơ hội xem xét sớm, hiệu quả hành vi chưa đo |
| Simplify | Lần tìm các lần sửa/quyết định | Lịch sử phiên bản và truy vết | Có thể đối chiếu hành động với dữ liệu hiệu lực |

Sự chuyển đổi quan trọng nhất là từ **phản ứng sau khi vượt** sang **xem xét nguy cơ trước cuối kỳ**. Khoảng cách còn lại là dữ liệu thu nhập, tiền khả dụng, nguồn giao dịch tự động và đánh giá với người dùng thật. Những phần này không được tính là lợi ích đã hoàn thành. Hệ thống là một công cụ hỗ trợ quyết định: nó cung cấp dự báo, giải thích, lịch sử và đối chiếu, còn chủ ngân sách chịu trách nhiệm lựa chọn hành động.
