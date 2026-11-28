# Kết quả kiểm thử theo use case

Kết quả nhóm e2e: chưa chạy e2e: playwright._impl._errors.Error: Cannot launch Node.js executable at D:\Nam4\HK1\Quan_Tri_Tac_Nghiep_TMDT\Bao\New\.venv\Lib\site-packages\playwright\driver\node.exe: [WinError 5] Access is denied.

| Test case | Chức năng | Mô tả | Kết quả mong muốn | Kết quả thực tế | Trạng thái |
|---|---|---|---|---|---|
| UC01-TC01 | Đặt hạn mức | chính | Lưu phiên bản hạn mức mới | Đạt theo JUnit XML | Pass |
| UC01-TC02 | Cảnh báo hạn mức nhóm | phụ | Hiện nhắc và cho tiếp tục hoặc sửa | Đạt theo JUnit XML | Pass |
| UC01-TC03 | Sửa hạn mức | chính | Giữ phiên bản cũ và tạo phiên bản mới | Đạt theo JUnit XML | Pass |
| UC02-TC01 | Ghi giao dịch | chính | Ghi giao dịch và cập nhật chi lũy kế | Đạt theo JUnit XML | Pass |
| UC02-TC02 | Nghi trùng | phụ | Yêu cầu xác nhận trước khi ghi | Đạt theo JUnit XML | Pass |
| UC02-TC03 | Giao dịch vượt ngưỡng | phụ | Gắn trạng thái chờ rà soát | Đạt theo JUnit XML | Pass |
| UC03-TC01 | Sửa hoặc xóa giao dịch | chính | Tạo revision | Đạt theo JUnit XML | Pass |
| UC03-TC02 | Sửa sau đóng kỳ | ngoại lệ | Từ chối; yêu cầu có lý do được ghi revision | Đạt theo JUnit XML | Pass |
| UC04-TC01 | Tạo nhóm chi | chính | Tạo nhóm thuộc người dùng | Đạt theo JUnit XML | Pass |
| UC04-TC02 | Sửa/lưu trữ nhóm chi | phụ | Cập nhật trạng thái nhóm | Đạt theo JUnit XML | Pass |
| UC04-TC03 | Truy cập chéo nhóm | ngoại lệ | Trả 404 và không lộ dữ liệu | Đạt theo JUnit XML | Pass |
| UC05-TC01 | Xem tổng quan | chính | Hiện hạn mức và tổng chi | chưa chạy e2e: playwright._impl._errors.Error: Cannot launch Node.js executable at D:\Nam4\HK1\Quan_Tri_Tac_Nghiep_TMDT\Bao\New\.venv\Lib\site-packages\playwright\driver\node.exe: [WinError 5] Access is denied | Chưa chạy |
| UC05-TC02 | Xem tổng quan không có dữ liệu | ngoại lệ | Hiện trạng thái rỗng | chưa chạy e2e: playwright._impl._errors.Error: Cannot launch Node.js executable at D:\Nam4\HK1\Quan_Tri_Tac_Nghiep_TMDT\Bao\New\.venv\Lib\site-packages\playwright\driver\node.exe: [WinError 5] Access is denied | Chưa chạy |
| UC06-TC01 | Xem dự báo | chính | Hiện dự báo và khoảng | Đạt theo JUnit XML | Pass |
| UC06-TC02 | Ngăn rò rỉ dữ liệu tương lai | ngoại lệ | Không dùng giao dịch nhập muộn | Đạt theo JUnit XML | Pass |
| UC07-TC01 | Xem và xử lý cảnh báo | chính | Lưu quyết định và thời điểm | chưa chạy e2e: playwright._impl._errors.Error: Cannot launch Node.js executable at D:\Nam4\HK1\Quan_Tri_Tac_Nghiep_TMDT\Bao\New\.venv\Lib\site-packages\playwright\driver\node.exe: [WinError 5] Access is denied | Chưa chạy |
| UC07-TC02 | Bác bỏ cảnh báo | phụ | Lưu quyết định; thiếu lý do bị từ chối | Đạt theo JUnit XML | Pass |
| UC07-TC03 | Hoãn cảnh báo | phụ | Cảnh báo vẫn mở và không phát lại trùng | Đạt theo JUnit XML | Pass |
| UC08-TC01 | Rà soát giao dịch | chính | Đổi trạng thái sang reviewed | Đạt theo JUnit XML | Pass |
| UC08-TC02 | Đề xuất rà soát chưa đủ mẫu | ngoại lệ | Không đưa ra kết luận rà soát vượt ngưỡng | Đạt theo JUnit XML | Pass |
| UC09-TC01 | Đóng kỳ và đối chiếu | chính | Lưu tổng chi | Đạt theo JUnit XML | Pass |
| UC09-TC02 | Giao dịch nhập muộn trước khi đóng | phụ | Cho nhập trước khi đóng kỳ | chưa chạy e2e: playwright._impl._errors.Error: Cannot launch Node.js executable at D:\Nam4\HK1\Quan_Tri_Tac_Nghiep_TMDT\Bao\New\.venv\Lib\site-packages\playwright\driver\node.exe: [WinError 5] Access is denied | Chưa chạy |
| UC09-TC03 | Đóng kỳ chưa đủ điều kiện | ngoại lệ | Từ chối đóng kỳ | chưa chạy e2e: playwright._impl._errors.Error: Cannot launch Node.js executable at D:\Nam4\HK1\Quan_Tri_Tac_Nghiep_TMDT\Bao\New\.venv\Lib\site-packages\playwright\driver\node.exe: [WinError 5] Access is denied | Chưa chạy |
| UC10-TC01 | Xem lịch sử phiên bản và quyết định | chính | Hiện thứ tự thời gian và tham chiếu bản ghi | chưa chạy e2e: playwright._impl._errors.Error: Cannot launch Node.js executable at D:\Nam4\HK1\Quan_Tri_Tac_Nghiep_TMDT\Bao\New\.venv\Lib\site-packages\playwright\driver\node.exe: [WinError 5] Access is denied | Chưa chạy |
| UC10-TC02 | Xem lịch sử trống | ngoại lệ | Hiện danh sách rỗng | chưa chạy e2e: playwright._impl._errors.Error: Cannot launch Node.js executable at D:\Nam4\HK1\Quan_Tri_Tac_Nghiep_TMDT\Bao\New\.venv\Lib\site-packages\playwright\driver\node.exe: [WinError 5] Access is denied | Chưa chạy |
