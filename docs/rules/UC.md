# Use case

Nguồn: `legacy/Bao_cao_do_an.docx`, bảng use case và mục đặc tả UC01, UC02, UC07, UC09. Nội dung chép nguyên văn.

| Mã | Use case | Quy tắc liên quan |
| --- | --- | --- |
| UC01 | Đặt hoặc sửa hạn mức | BR01–BR04 |
| UC02 | Ghi giao dịch | BR05, BR06, BR08, BR16 |
| UC03 | Sửa hoặc xóa giao dịch | BR07 |
| UC04 | Quản lý nhóm chi | BR02 |
| UC05 | Xem tổng quan ngân sách và chi lũy kế | BR01, BR06 |
| UC06 | Xem dự báo cuối kỳ | BR09, BR10 |
| UC07 | Xử lý cảnh báo | BR11–BR15 |
| UC08 | Rà soát giao dịch vượt ngưỡng | BR16 |
| UC09 | Đóng kỳ và đối chiếu | BR17, BR18 |
| UC10 | Xem lịch sử phiên bản và quyết định | BR03, BR07, BR14 |

## Đặc tả đầy đủ

### UC01 – Đặt hoặc sửa hạn mức

Tiền điều kiện: người dùng đã đăng nhập; kỳ đang mở.  
Luồng chính: nhập hạn mức tổng (và hạn mức nhóm nếu cần); hệ thống kiểm tra BR02; lưu thành phiên bản mới có hiệu lực từ thời điểm đặt; hiển thị phiên bản hiện hành.  
Luồng thay thế: tổng hạn mức nhóm lớn hơn hạn mức tổng thì hệ thống nhắc và cho chọn tiếp tục hoặc sửa.  
Hậu điều kiện: phiên bản cũ vẫn được lưu; cảnh báo sau đó dùng phiên bản mới.  

### UC02 – Ghi giao dịch

Tiền điều kiện: kỳ đang mở.  
Luồng chính: nhập ngày, số tiền, loại, nhóm, phương thức; hệ thống kiểm tra BR05; lưu giao dịch cùng thời điểm nhập; cộng chi lũy kế.  
Luồng thay thế: nghi trùng thì hỏi giữ hay hủy (BR08); giao dịch vượt ngưỡng thì vào danh sách rà soát (BR16).  
Hậu điều kiện: chi lũy kế được cập nhật; dự báo ở mốc kế tiếp dùng giao dịch này.  

### UC07 – Xử lý cảnh báo

Tiền điều kiện: có cảnh báo đang mở của kỳ.  
Luồng chính: xem cảnh báo (dự báo, hạn mức, mức chênh, nhóm chi chính, phương pháp); chọn xác nhận; chọn hành động hoãn chi, điều chỉnh hạn mức (chuyển sang UC01) hoặc giữ nguyên; hệ thống lưu quyết định kèm thời điểm.  
Luồng thay thế: bác bỏ kèm lý do bắt buộc; hoặc hoãn xem, cảnh báo vẫn mở và không phát lại theo BR13.  
Hậu điều kiện: cảnh báo ở trạng thái đã xử lý; quyết định truy vết được.  

### UC09 – Đóng kỳ và đối chiếu

Tiền điều kiện: kỳ đã đến ngày cuối.  
Luồng chính: người dùng đóng kỳ; hệ thống tính tổng chi thực tế; so với hạn mức (BR18); đối chiếu từng dự báo, cảnh báo và hành động; hiển thị báo cáo đúng, sai, bỏ sót.  
Luồng thay thế: còn giao dịch nhập muộn thì cho nhập bổ sung trước khi đóng; sửa sau khi đóng tạo phiên bản và ghi lý do (BR17).  
Hậu điều kiện: kỳ bị khóa; kết quả đối chiếu được lưu.  

