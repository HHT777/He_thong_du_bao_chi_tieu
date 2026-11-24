# Thẻ dữ liệu Berka / PKDD'99 Financial

## Nguồn và tình trạng tại P3

Nguồn là bảng `trans` của [CTU Relational Repository — Financial](https://relational.fel.cvut.cz/dataset/Financial), bản dữ liệu giao dịch ngân hàng Séc đã ẩn danh của thử thách PKDD'99, do Petr Berka và Marta Šochorová soạn. File cục bộ là `data/external/berka/trans.csv` (xuất CTU), SHA-256 `0ddd7cf4dcf4ecba601683885bd5bfd77bddfae859408e3be74fae52e9238db7`; **dữ liệu thô không được commit**. Nguồn thống kê: [`berka_source_inspection.json`](../artifacts/results/berka_source_inspection.json).

File có **1.056.320** dòng, **4.500** tài khoản, từ **1993-01-01 đến 1998-12-31**. Các cột thật: `trans_id, account_id, date, type, operation, amount, balance, k_symbol, bank, account`. Trung vị là **65 giao dịch/tài khoản-năm có quan sát** và **5 giao dịch/tài khoản-tháng có quan sát**; con số khoảng 52/năm trong prompt là mô tả nguồn trước khi kiểm tra, không thay thế thống kê đã đo. Không có phân loại chi tiêu hoặc hạn mức ngân sách do khách hàng đặt. Giao dịch ghi nợ là **dòng tiền ra tài khoản ngân hàng**, có thể gồm lệnh thanh toán định kỳ và chuyển khoản; **không phải chi tiêu hộ gia đình có phân loại**. Hạn mức trong thực nghiệm là đại diện tính từ ba tháng trước, không phải ngân sách thực tế.

## Kiểm tra bắt buộc trước thực nghiệm thật

Đã chạy `scripts/inspect_berka.py` chỉ trên dữ liệu nguồn; **chưa chạy mô hình** tại bước kiểm tra. Giá trị `type` thực tế: `VYDAJ` **634.571**, `PRIJEM` **405.083**, `VYBER` **16.666**. Giá trị `operation`: `VYBER` **434.918**, `PREVOD NA UCET` **208.283**, rỗng **183.114**, `VKLAD` **156.743**, `PREVOD Z UCTU` **65.226**, `VYBER KARTOU` **8.036**. Số dòng theo năm 1993–1998: **28.205; 91.628; 133.022; 196.779; 284.409; 322.277**; cả sáu năm đủ 12 tháng.

**Nhãn ghi nợ được chọn: `VYDAJ` và `VYBER`.** Kiểm chứng bằng `balance` sau giao dịch: sắp theo tài khoản/ngày/`trans_id`, chỉ xét ngày có đúng một giao dịch và ngày trước cũng đơn lẻ để tránh thứ tự giao dịch cùng ngày. Trong các dòng ấy, `VYDAJ` có **258.826/259.995** làm `balance` giảm đúng `amount`, `VYBER` **9.592/9.597** làm giảm; `PRIJEM` **132.698/137.349** làm tăng. Các dòng còn lại không được suy đoán lại nhãn; có thể do thiếu giao dịch/biến động số dư khác. `operation` hỗ trợ cách hiểu chuyển tiền đi/rút tiền. Nhãn và cách lọc đã khóa ở [011](decisions/011-p3-berka-years.md).

Năm chia tập: train **1993–1996**, validation **1997**, test **1998**. Sàn 10% từ train và hàng đủ lịch sử là **3.263,2 đơn vị tiền nguồn**, không tính lại trên validation/test. Hai định dạng ngày được hỗ trợ: `YYMMDD` của `.asc` và ISO của CSV. File hiện tại không có cột ngày nhập riêng; bộ nạp dùng ngày giao dịch làm ngày có sẵn, nên **không thể kiểm tra giao dịch nhập muộn thật**. Fixture BR06 vẫn kiểm tra điều kiện hai ngày khi cột ngày nhập tồn tại.

## Cấu trúc dòng tiền ra và dịch chuyển theo năm (P3b)

Nguồn: [`external_berka.json`](../artifacts/results/external_berka.json), khóa `source_findings` và `margins.*.counts`. Tỷ trọng dưới đây tính theo **tổng số tiền** của hai loại ghi nợ đã khóa, không phải tỷ trọng số giao dịch. Theo `operation`: `VYBER` **77,20%**, `PREVOD NA UCET` **22,20%**, `VYBER KARTOU` **0,60%**. Theo `k_symbol`: rỗng hoặc chỉ có khoảng trắng **80,84%**, `SIPO` **16,45%**, `UVER` **1,82%**, `POJISTNE` **0,80%**, `SLUZBY` **0,09%**, `SANKC. UROK` khoảng **0,001%**. Tách rỗng và khoảng trắng nguyên dạng trong JSON; không tự gán nhãn chi tiêu cho các giá trị đó.

Định nghĩa mô tả khoản cố định hằng tháng: **cùng tài khoản, operation, k_symbol, số tiền đúng bằng nhau ở ít nhất ba tháng liên tiếp**. Có **4.391/4.500** tài khoản thỏa ít nhất một chuỗi như vậy. Đây không chứng minh khoản đó là chi tiêu hộ gia đình hay là nguyên nhân mô hình cây có chi phí thấp hơn LR; giả thuyết đó **chưa kiểm chứng**.

| Năm | Số giao dịch | Tài khoản có giao dịch | Trung vị giao dịch/tài khoản-tháng có quan sát | Tỷ lệ kỳ vượt margin 0,05 sau lọc |
| --- | ---: | ---: | ---: | ---: |
| 1993 | 28.205 | 1.139 | 3 | chưa đủ lịch sử |
| 1994 | 91.628 | 1.578 | 5 | 40,25% |
| 1995 | 133.022 | 2.239 | 6 | 38,86% |
| 1996 | 196.779 | 3.602 | 5 | 38,27% |
| 1997 | 284.409 | 4.496 | 6 | 38,67% |
| 1998 | 322.277 | 4.492 | 6 | 36,25% |

Các tỷ lệ vượt dùng đúng hàng đủ điều kiện lịch sử 12 tháng và sàn train; chúng không đại diện cho mọi tài khoản-tháng của file. Từ train 1993–1996 đến test 1998, số tài khoản quan sát và mật độ giao dịch/tháng thay đổi đáng kể. Không thể quy một mình sự thay đổi kết quả mô hình cho khoản định kỳ hoặc mật độ giao dịch.

## Cách tái lập và quyền sử dụng

1. Người dùng **tự kiểm tra điều khoản nguồn** tại trang CTU trước khi tải, dùng hoặc phân phối dữ liệu; tài liệu này không khẳng định giấy phép tái phân phối.
2. Chạy `python scripts/download_berka.py` với môi trường đã cài tùy chọn `external`, hoặc tự xuất bảng `trans` vào một trong hai đường dẫn trên. Không commit dữ liệu thô.
3. Kiểm tra lại nguồn bằng `.\.venv\Scripts\python.exe scripts/inspect_berka.py --debit-type VYDAJ --debit-type VYBER`, đối chiếu SHA và quyết định [011](decisions/011-p3-berka-years.md).
4. Chạy `.\.venv\Scripts\python.exe experiments/external_berka.py --debit-type VYDAJ --debit-type VYBER --train-years 1993,1994,1995,1996 --validation-year 1997 --test-year 1998`. Lưới biên cố định được tính toàn bộ; số liệu và SHA nguồn ghi trong `artifacts/results/external_berka.json`.

## Giới hạn diễn giải

Dữ liệu ngân hàng Séc thập niên 1990 có hành vi và đơn vị tiền khác bối cảnh sản phẩm; giao dịch thưa làm mốc sớm và quy tắc tỷ lệ dễ kém ổn định. Tháng không giao dịch được giữ với dòng tiền ra bằng 0. Hiệu chuẩn và chọn θ dùng validation theo năm lịch; kiểm tra dùng năm cuối. T2 không fit lại dự báo điểm trên Berka. Dữ liệu này không có bằng chứng về nhãn “chi tiêu hộ gia đình”.
