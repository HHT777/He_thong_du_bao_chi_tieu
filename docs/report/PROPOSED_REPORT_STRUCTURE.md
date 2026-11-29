# Đề cương báo cáo sau audit

**Đã chốt CONFIRM-07=A và CONFIRM-10=A:** giữ năm chương theo `docs/report/template/Mau_bao_cao.docx`; thu nhập/tiền khả dụng/báo cáo phân bổ chỉ là nhu cầu AS-IS hoặc hướng phát triển, không mô tả như chức năng đã hoàn thành. Cải tiến quy trình được gói trong Chương 1–2. Phụ lục không tính vào giới hạn theo xác nhận trước đó của giảng viên, nhưng bản Word cũng cần gọn vì yêu cầu mới là 15–25 trang, Times New Roman 13, giãn dòng 1,3, căn đều. Ngân sách nội dung chính dưới đây là dự kiến; bản Word đầy đủ đã được Word đo 25 trang, chưa rà ảnh từng trang.

| Phần | Nội dung chính và chứng cứ | Trang dự kiến |
|---|---|---:|
| Mở đầu | Bối cảnh, câu hỏi, mục tiêu LO1–LO3, phạm vi mô phỏng/Berka và giới hạn khảo sát | 1 |
| Chương 1. Phân tích yêu cầu và thực trạng | Hai AS-IS tóm tắt, một bảng vấn đề–nguyên nhân–ảnh hưởng, nhu cầu, BR/UC/NFR trọng tâm | 3 |
| Chương 2. Mô hình hóa chức năng và cấu trúc | Hai TO-BE tóm tắt, use case và 2–3 sơ đồ tiêu biểu có diễn giải; chi tiết để ngoài bản Word | 4 |
| Chương 3. Thiết kế hệ thống | Kiến trúc, ERD rút gọn, as-of, cảnh báo/DSS và an toàn | 3 |
| Chương 4. Hiện thực | Một luồng xuyên suốt và ảnh giao diện tiêu biểu, giới hạn vận hành | 2 |
| Chương 5. Kiểm thử và đánh giá | Bảng test/RTM tổng hợp, kết quả mô phỏng và Berka, CI, giới hạn | 4 |
| Kết luận | Kết quả thực hiện, giới hạn, việc đề xuất | 1 |
| **Tổng nội dung chính** | Chưa gồm bìa, mục lục, tham khảo, phụ lục | **18** |

Phụ lục Word chỉ giữ chỉ mục nguồn và thông tin cần bảo vệ; đặc tả 10 UC, từ điển 86 cột, RTM, test cases, API và sơ đồ chi tiết vẫn có ở các tệp riêng trong repo, tránh lặp hàng chục trang vào Word. SIPOC, RACI, PDCA không đưa vào bản Word nếu không làm sáng tỏ quyết định nghiệp vụ. Trường hợp Long Thành/BIDV chỉ dùng nếu có trích dẫn được kiểm chứng; không coi là khảo sát của nhóm. Không chuyển lập luận cốt lõi khỏi thân báo cáo.

Quyết định còn chờ: `TODO_CONFIRMATION.md` CONFIRM-06 (hai trường hợp tham chiếu) và thông tin hành chính. CONFIRM-07/10 đã chốt như trên. Sản phẩm thứ hai trong yêu cầu nộp chưa được người dùng nêu, nên chưa ghi giả định. Các quyết định nghiên cứu 005/006/007 và model active không bị thay đổi.
