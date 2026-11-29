# Đối chiếu báo cáo đề tài cũ

PDF gốc `docs/report/Đề tài_Xây dựng hệ thống quản lý chi tiêu ngân sách tích hợp dự báo vượt ngân sách bằng học máy _Nhóm 5 (1).pdf` đã được bổ sung (20 trang). Văn bản PDF được trích theo đối tượng trang; một số dấu bị giải mã sai nên mô tả dưới đây chỉ giữ ý nhận diện rõ. Nguồn bổ sung: `legacy/Bao_cao_tong_the_quan_ly_ngan_sach.docx` (157 đoạn, 25 bảng) và `legacy/Bao_cao_do_an.docx` (116 đoạn, 8 bảng). Chưa kiểm tra ảnh render PDF.

| ID | Nội dung báo cáo cũ | Vị trí nguồn cũ | Nội dung tương ứng báo cáo mới | Trạng thái hiện thực | Mức độ kế thừa | Đề xuất |
|---|---|---|---|---|---|---|
| L01 | AS-IS lập kế hoạch/phân bổ: thu nhập, chi cố định, tiền khả dụng, hạn mức | PDF gốc tr. 1–2; DOCX legacy đoạn 53–57 | Chương 1 mục 1.3 chỉ có bảng AS-IS gộp | Hạn mức có; quản lý thu nhập/tiền khả dụng chưa thấy trong UC/DB | Đã kế thừa một phần | Viết lại luồng AS-IS như giả thuyết; đánh dấu phần thu nhập ngoài hiện thực |
| L02 | AS-IS ghi nhận/theo dõi/kiểm soát | PDF gốc tr. 3–5; DOCX legacy đoạn 58–62 | Chương 1 mục 1.3, UC02, sơ đồ hoạt động | Giao dịch, tổng hợp và cảnh báo đã hiện thực | Đã thay đổi theo hiện thực mới | Tách luồng riêng, thêm nhập muộn/nghi trùng/revision |
| L03 | Vấn đề, nguyên nhân, ảnh hưởng | Cùng tệp, mục 3.4, bảng 5 | Chương 1 bảng AS-IS/TO-BE | Chưa có khảo sát thực địa | Đã kế thừa một phần | Dựng ma trận vấn đề–giải pháp, giữ nhãn giả thuyết |
| L04 | Quy trình tổng thể TO-BE | Cùng tệp, đoạn 79–84 | `diagrams/16_bpmn_to_be.puml` và chương 3 mục 3.4 | Luồng hạn mức–giao dịch–dự báo–quyết định–đóng kỳ có mã | Đã thay đổi theo hiện thực mới | Nối hai luồng đầu vào, đặt trách nhiệm rõ |
| L05 | Quy tắc/UC, mô hình dữ liệu | Cùng tệp, bảng 8–14 | BR01–BR19, UC01–UC10, ERD 10 bảng | Có mã và test tương ứng | Đã thay đổi theo hiện thực mới | Dùng nguồn hiện hành, không chép số cũ |
| L06 | Sáu cải tiến lập kế hoạch, chi tiết ở bảng dưới | PDF gốc tr. 8–10, mục 3.1.1 | Mới phản ánh phần hạn mức | Chưa hiện thực đủ sáu | Đã kế thừa một phần | Chỉ đưa vào TO-BE phần có mã; các phần khác ghi đề xuất |
| L07 | Tám cải tiến ghi nhận/kiểm soát, chi tiết ở bảng dưới | PDF gốc tr. 11–14, mục 3.1.2 | UC02–10, BR05–19 | Hiện thực nhiều bước, có khác biệt so với PDF cũ | Đã thay đổi theo hiện thực mới | Đối chiếu từng hoạt động với API/UI và test |
| L08 | Trường hợp tham chiếu Long Thành/BIDV | PDF gốc tr. 2 và tr. 4 | Không xuất hiện trong báo cáo mới | Ví dụ tham chiếu, không phải chức năng | Bị thiếu | Chỉ đưa vào khi có nguồn bên ngoài và nhãn phạm vi tổ chức rõ |

## Danh sách 6 + 8 hoạt động từ PDF gốc

| Mã | Hoạt động nêu trong PDF | Trang | Liên hệ hiện thực hiện tại | Mức độ kế thừa |
|---|---|---:|---|---|
| K1 | Nhập và quản lý thông tin thu nhập | 8 | Không thấy UC/DB thu nhập | Bị thiếu |
| K2 | Thiết lập ngân sách tổng từng kỳ | 9 | UC01, budget period/limit | Đã thay đổi theo hiện thực mới |
| K3 | Phân bổ hạn mức theo danh mục | 9 | UC01, budget limit theo nhóm | Đã thay đổi theo hiện thực mới |
| K4 | Tổng hợp chi các kỳ trước | 9 | Có lịch sử kỳ/giao dịch; chưa xác nhận báo cáo hỗ trợ phân bổ | Đã kế thừa một phần |
| K5 | Báo cáo lịch sử hỗ trợ quyết định phân bổ | 10 | Chưa có bằng chứng chức năng chuyên biệt | Bị thiếu |
| K6 | So tổng hạn mức phân bổ với số tiền khả dụng | 10 | Không có dữ liệu tiền khả dụng được xác nhận | Bị thiếu |
| C1 | Ghi nhận khoản thu và chi | 11 | UC02 ghi giao dịch chi; thu chưa xác nhận | Đã kế thừa một phần |
| C2 | Phân loại giao dịch theo danh mục | 11 | UC04/nhóm chi | Đã thay đổi theo hiện thực mới |
| C3 | Lưu trữ tập trung lịch sử giao dịch | 12 | Transaction/revision/audit | Đã thay đổi theo hiện thực mới |
| C4 | Tự tính tổng chi theo danh mục | 12 | Tổng hợp giao dịch/overview | Đã kế thừa một phần |
| C5 | Đối chiếu số tiền chi với hạn mức | 13 | Overview và reconciliation | Đã thay đổi theo hiện thực mới |
| C6 | Hiển thị tình trạng sử dụng ngân sách | 13 | Dashboard | Đã thay đổi theo hiện thực mới |
| C7 | Dự báo tổng chi cuối kỳ bằng mô hình học máy | 14 | Forecast/active model | Đã thay đổi theo hiện thực mới |
| C8 | Cảnh báo nguy cơ vượt ngân sách | 14 | Alert/decision | Đã thay đổi theo hiện thực mới |

AS-IS trong nguồn DOCX cũ được ghi là **giả thuyết**, chưa phỏng vấn/khảo sát. PDF cũ tr. 5 cũng gọi các vấn đề là điều cần khảo sát. Các ví dụ Long Thành/BIDV thuộc tổ chức khác, không chứng minh hành vi người dùng cá nhân. Lệnh kiểm tra chỉ đọc `legacy/`; không sửa tệp gốc.
