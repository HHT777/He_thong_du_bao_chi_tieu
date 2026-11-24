# 010 — Thiết kế kiểm chứng Berka P3, khóa trước kết quả

## Bối cảnh

Tên `008-p3-berka-design.md` trong yêu cầu đã trùng với quyết định P2 `008-e4-cell-provenance.md`; giữ nguyên lịch sử và dùng số kế tiếp **010**. Chưa có `data/external/berka/trans.csv` hay `trans.asc` khi khóa tài liệu này. Không xem kết quả mô hình trước quyết định.

## Lựa chọn cố định

- Lưới biên hạn mức là **{0; 0,05; 0,10; 0,15}**. Báo cáo cả bốn biên. `0,05` là cột mặc định từ trước, không chọn lại theo kết quả. Hạn mức đại diện tháng `m` bằng số nguyên làm tròn của trung bình dòng tiền ra **ba tháng liền trước** nhân `(1+margin)`; tháng không giao dịch có tổng bằng 0. Chỉ xét tài khoản có ít nhất 12 tháng lịch sử trước `m`.
- Sàn trung bình ba tháng được tính **duy nhất trên các hàng thuộc giai đoạn huấn luyện**, trước lọc sàn, bằng phân vị thực nghiệm 10% của trung bình ba tháng; giữ nguyên ngưỡng số đó cho kiểm định và kiểm tra. Giữ hàng khi trung bình ba tháng **lớn hơn** sàn. Không hiệu chỉnh sàn hay biên theo điểm số.
- Chia theo **năm lịch**, không trộn tháng/tài khoản: huấn luyện ở mọi năm đầu có đủ dữ liệu, kiểm định ở năm kế cuối, kiểm tra ở năm cuối có đủ dữ liệu. Năm cụ thể chỉ được ghi sau khi xem **số dòng/năm của file thật**, trước mọi kết quả mô hình; nếu file không có, để trạng thái chưa xác định và không chạy T1/T2. Cần ít nhất ba năm lịch và đủ lịch sử 12 tháng trước hàng đầu tiên được chấm.
- Dùng cùng `FEATURES`, `make_models`, `evaluate_alerts`, `tune_theta`, `wape`, bootstrap cặp theo tài khoản của `src/ngansach`; chạy `n_jobs=1`. Mô hình/chính sách khuyến nghị sản phẩm LR/θ không đổi. T1 fit train Berka, chọn ngưỡng trên validation Berka, chấm test Berka. T2 fit trên S0 mô phỏng, áp dụng nguyên trạng trên Berka; ngưỡng θ chỉ được chọn bằng validation Berka để đo cảnh báo trên thang hạn mức đại diện, không fit lại dự báo điểm. Báo các baseline cùng quy trình.
- Chỉ nói **“mô hình X tốt hơn LR”** khi CI bootstrap 95% của hiệu cặp theo **tài khoản** không chứa 0. T2 được gọi **“đạt”** khi WAPE ngày 20 của mô hình huấn luyện trên S0 không lớn hơn `1,20 ×` WAPE của LR huấn luyện Berka **và** chi phí `k=3` không lớn hơn chi phí LR Berka `+0,03`; nếu một điều kiện không thỏa, ghi **“không chuyển giao được”**. Đánh giá này cho cả bốn biên; biên 0,05 là cột mặc định để diễn giải, không tái chọn biên.
- Dữ liệu thật là **dòng tiền ra tài khoản ngân hàng** Cộng hòa Séc, không phải chi tiêu hộ gia đình có phân loại. Hạn mức là đại diện, không phải hạn mức do người dùng đặt. Nếu mạng/file không sẵn, chỉ chạy fixture tự sinh mang nhãn `SYNTHETIC_FIXTURE`, kết quả chính ghi `data_not_available` và không in số liệu Berka.

## Lý do và cách đảo ngược

Chia năm và sàn tính từ train tránh nhìn trước giai đoạn test; lưới cố định tránh chọn kết quả đẹp. Mốc năm cụ thể phải dựa vào phân phối dòng thật thay vì trí nhớ về phạm vi bộ dữ liệu. Nếu cần định nghĩa khác, thêm quyết định mới và lưới mới trước khi chạy, không sửa quyết định này sau khi xem kết quả.
