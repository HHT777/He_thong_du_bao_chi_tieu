# Kiểm chứng ngoài mô phỏng P3: chờ dữ liệu Berka thật

Nguồn trạng thái: [`external_berka.json`](../../artifacts/results/external_berka.json). `data_source=real_public_bank_outflow_proxy_budget`, `status=data_not_available`. Lệnh tải đã trả hướng dẫn nhập tay; chưa có `trans.csv` hoặc `trans.asc`. **Không có kết quả T1/T2 để kết luận mô hình hơn LR hay mô phỏng chuyển giao được.** Không có số liệu Berka nào trong báo cáo này.

Mã đã chuẩn bị loader ngày `YYMMDD`/ISO, bảng dòng tiền ra theo tháng, hạn mức đại diện nhân quả, chia năm lịch, lưới biên đã khóa và bootstrap theo tài khoản. Fixture test tự sinh có nhãn `SYNTHETIC_FIXTURE`; kết quả fixture chỉ kiểm tra đường chạy mã, không được dùng làm kết quả ngân hàng. Phân phối số dòng/năm, tên cột và giá trị `type`/`operation` **chưa được xác nhận** vì thiếu file thật.

Khi có file thật, chạy bước kiểm tra nguồn theo [thẻ dữ liệu](../data_card_berka.md), ghi năm cụ thể trước khi chấm mô hình, sau đó chạy T1/T2 và cập nhật báo cáo từ JSON. Lưới biên {0; 0,05; 0,10; 0,15} giữ nguyên; 0,05 chỉ là cột mặc định. Không chọn lại biên, sàn, năm hay tham số sau khi thấy kết quả.

Berka là **dòng tiền ra tài khoản ngân hàng**, không phải chi tiêu hộ gia đình có phân loại; hạn mức chỉ là đại diện. Mô tả nguồn ước tính giao dịch thưa khoảng **52/năm/tài khoản**, chưa đo lại trong phiên này. Người dùng tự kiểm tra điều khoản của nguồn trước khi sử dụng. Mọi kết luận của phần mô phỏng trước đây **chỉ áp dụng cho các kịch bản đã tạo**.
