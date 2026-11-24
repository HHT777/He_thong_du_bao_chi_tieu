# Thẻ dữ liệu Berka / PKDD'99 Financial

## Nguồn và tình trạng tại P3

Nguồn dự kiến là bảng `trans` của [CTU Relational Repository — Financial](https://relational.fel.cvut.cz/dataset/Financial), bản dữ liệu giao dịch ngân hàng Séc đã ẩn danh của thử thách PKDD'99, do Petr Berka và Marta Šochorová soạn. File cục bộ chấp nhận là `data/external/berka/trans.csv` (xuất CTU) hoặc `trans.asc` (bản gốc). **Hiện chưa có file thật trong repo hoặc máy chạy P3**; `artifacts/results/external_berka.json` ghi `data_not_available`.

Theo mô tả nguồn trong [`prompts/P3_du_lieu_that_berka.md`](../prompts/P3_du_lieu_that_berka.md), giao dịch thưa, khoảng **52 giao dịch/tài khoản/năm**. Đây là số mô tả nguồn, **chưa đo lại từ file thật**. Không có phân loại chi tiêu hoặc hạn mức ngân sách do khách hàng đặt. Giao dịch ghi nợ là **dòng tiền ra tài khoản ngân hàng**, có thể gồm lệnh thanh toán định kỳ và chuyển khoản; **không phải chi tiêu hộ gia đình có phân loại**. Hạn mức trong thực nghiệm là đại diện tính từ ba tháng trước, không phải ngân sách thực tế.

## Kiểm tra bắt buộc trước thực nghiệm thật

Chạy `python experiments/external_berka.py --inspect` sau khi đặt file. Lệnh này chỉ in tên cột, số dòng theo năm, các giá trị và tần suất `type`/`operation`; chưa chạy mô hình. Xác định nhãn ghi nợ từ **giá trị quan sát thực tế**, ghi vào thẻ này, rồi khóa năm huấn luyện/kiểm định/kiểm tra ở quyết định bổ sung trước khi chạy T1/T2. Không dùng nhãn ghi nợ hay năm suy đoán từ trí nhớ. Hai định dạng ngày được hỗ trợ: `YYMMDD` của `.asc` và ngày ISO của CSV. Nếu có ngày nhập riêng, đặc trưng tại mốc chỉ dùng giao dịch có cả ngày giao dịch và ngày nhập không sau mốc.

**Chưa xác nhận từ dữ liệu thật:** tên cột sau xuất, nhãn ghi nợ, giá trị `operation`, số dòng/năm, năm chia tập, ngưỡng sàn 10% và mọi chỉ số T1/T2. Không diễn giải fixture tự sinh là quan sát ngân hàng.

## Cách tái lập và quyền sử dụng

1. Người dùng **tự kiểm tra điều khoản nguồn** tại trang CTU trước khi tải, dùng hoặc phân phối dữ liệu; tài liệu này không khẳng định giấy phép tái phân phối.
2. Chạy `python scripts/download_berka.py` với môi trường đã cài tùy chọn `external`, hoặc tự xuất bảng `trans` vào một trong hai đường dẫn trên. Không commit dữ liệu thô.
3. Chạy `python experiments/external_berka.py --inspect`, ghi các giá trị nguồn và năm cụ thể theo quyết định [010](decisions/010-p3-berka-design.md).
4. Sau khi khóa năm, chạy `python experiments/external_berka.py --debit-type <nhãn thực tế> --train-years <các năm> --validation-year <năm> --test-year <năm>`. Lưới biên cố định được tính toàn bộ; số liệu và SHA nguồn ghi trong `artifacts/results/external_berka.json`.

## Giới hạn diễn giải

Dữ liệu ngân hàng Séc thập niên 1990 có hành vi và đơn vị tiền khác bối cảnh sản phẩm; giao dịch thưa làm mốc sớm và quy tắc tỷ lệ dễ kém ổn định. Tháng không giao dịch được giữ với dòng tiền ra bằng 0. Hiệu chuẩn và chọn θ dùng validation theo năm lịch; kiểm tra dùng năm cuối. T2 không fit lại dự báo điểm trên Berka. Dữ liệu này không có bằng chứng về nhãn “chi tiêu hộ gia đình”.
