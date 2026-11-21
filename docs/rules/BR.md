# Quy tắc nghiệp vụ

Nguồn: `legacy/Bao_cao_do_an.docx`, bảng quy tắc nghiệp vụ. Nội dung chép nguyên văn.

| Mã | Nội dung | Trạng thái |
| --- | --- | --- |
| BR01 | Mỗi ngân sách gắn với một kỳ (tháng dương lịch) và một người dùng. | Chốt |
| BR02 | Hạn mức tổng bắt buộc; hạn mức nhóm tùy chọn. Tổng hạn mức nhóm lớn hơn hạn mức tổng thì hệ thống nhắc, không chặn. | Chốt |
| BR03 | Hạn mức có hiệu lực từ thời điểm đặt. Mỗi lần sửa tạo phiên bản mới, không ghi đè. | Chốt |
| BR04 | Mỗi cảnh báo ghi phiên bản hạn mức đã dùng khi phát. | Chốt |
| BR05 | Giao dịch gồm ngày, số tiền lớn hơn 0, loại, nhóm, phương thức; ngày không ở tương lai. | Chốt |
| BR06 | Lưu riêng ngày giao dịch và thời điểm nhập. Dự báo tại ngày d chỉ dùng giao dịch đã nhập đến d. | Chốt |
| BR07 | Sửa hoặc xóa giao dịch lưu phiên bản (xóa mềm) và tính lại chi lũy kế. Cảnh báo đã phát không bị viết lại. | Chốt |
| BR08 | Giao dịch nghi trùng (cùng ngày, số tiền, nhóm) thì hỏi người dùng, không tự xóa. | Đề xuất |
| BR09 | Dự báo chạy ở các mốc cố định của kỳ, chỉ dùng dữ liệu đến ngày d. Mốc: ngày 10, 15, 20, 25. | Đề xuất |
| BR10 | Thiếu lịch sử hoặc thiếu giao dịch thì dùng phương pháp dự phòng, gắn nhãn độ tin cậy thấp và nêu dữ liệu thiếu. | Chốt |
| BR11 | Phát cảnh báo khi dự báo tổng chi lớn hơn hoặc bằng θ nhân hạn mức tổng hiện hành; θ chọn trên tập kiểm định. | Đề xuất |
| BR12 | Mỗi cảnh báo gồm dự báo, hạn mức, mức chênh, nhóm chi đóng góp chính, phương pháp và ngày dữ liệu cuối. | Chốt |
| BR13 | Mỗi kỳ chỉ có một cảnh báo đang mở. Chỉ phát lại khi dự báo tăng thêm 5% so với lần trước, hạn mức đổi, hoặc cảnh báo cũ đã xử lý. | Cần chốt |
| BR14 | Người dùng xác nhận, bác bỏ (kèm lý do) hoặc hoãn; kèm hành động hoãn chi, điều chỉnh hạn mức hoặc giữ nguyên. Lưu thời điểm quyết định. | Chốt |
| BR15 | Bác bỏ không xóa cảnh báo. Đối chiếu cuối kỳ so với tổng chi thực tế, không so với quyết định của người dùng. | Chốt |
| BR16 | Giao dịch lớn hơn 3 lần trung vị cùng nhóm hoặc hơn 30% hạn mức tổng vào danh sách rà soát. Chỉ là gợi ý, không tự động là sai, không chặn việc ghi. | Cần chốt |
| BR17 | Đóng kỳ: đối chiếu dự báo, cảnh báo, hành động với tổng chi thực tế. Sửa dữ liệu sau khi đóng phải tạo phiên bản và ghi lý do. | Chốt |
| BR18 | Vượt ngân sách là tổng chi cuối kỳ lớn hơn hạn mức tổng hiệu lực cuối kỳ. Chưa chốt dùng hạn mức tại thời điểm cảnh báo hay cuối kỳ. | Cần chốt |
| BR19 | Dữ liệu của một người dùng chỉ người đó được truy cập. | Chốt |
