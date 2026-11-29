# Kiểm tra chuyển giao trên dữ liệu Berka/PKDD'99

## Nguồn, ý nghĩa và lọc dữ liệu

Nguồn đã dùng là bảng `trans` xuất CSV từ CTU Relational Repository, giao dịch tài khoản ngân hàng Séc đã ẩn danh, 1993–1998. File gốc cục bộ có **1.056.320 dòng**, **4.500 tài khoản**, các cột `trans_id, account_id, date, type, operation, amount, balance, k_symbol, bank, account`. Gói này **không chứa file thô hay mẫu tài khoản thật**. Nguồn: `artifacts/results/berka_source_inspection.json`, `docs/data_card_berka.md`; điều khoản nguồn cần người dùng tự kiểm tra.

Nhãn dòng tiền ra được xác nhận từ biến động `balance`: `VYDAJ` và `VYBER`; `PRIJEM` là dòng vào. Không sử dụng `operation` để tự suy ra nhóm chi tiêu hộ gia đình. `src/ngansach/data/berka.py:load_transactions` đọc ngày ISO hoặc YYMMDD, kiểm tra cột bắt buộc, số tiền hữu hạn và không âm. CSV nguồn **không có ngày nhập riêng**, loader đặt `entry_date=date`; vì thế không đo được giao dịch nhập muộn thực. `monthly_outflow_table` giữ cả tháng không có ghi nợ, cộng ngày thực tế theo lịch, rồi tạo chi lũy kế ở ngày 5/10/15/20/25/30. Khoản ghi nợ ở tháng không được biến thành giao dịch mô phỏng 30 ngày.

Năm train **1993–1996**, validation **1997**, test **1998**. Hạn mức đại diện tháng `m` dùng **trung bình chi ba tháng trước** nhân `(1+margin)` và làm tròn; margin cố định `{0;0,05;0,10;0,15}`. Sàn phân vị 10% của trung bình ba tháng trước trong **train** cho hàng có ≥12 tháng lịch sử là **3.263,2 đơn vị tiền nguồn**; chỉ giữ hàng có lịch sử đủ và trung bình lớn hơn sàn. Sàn và năm được khóa ở quyết định 010/011 trước khi chạy mô hình. Hạn mức này là **đại diện nhân quả**, không phải ngân sách khách hàng đặt.

Sau lọc, ở mỗi margin có **169.044 hàng mốc train** (42.261 kỳ), **127.140 validation** (31.785 kỳ), **175.216 test** (43.804 kỳ) và **4.375 tài khoản test**; số tài khoản mỗi tập có thể chồng nhau. Phân biệt con số này với 1.056.320 giao dịch thô. Trung vị nguồn là **65 giao dịch/tài khoản-năm có quan sát** và **5 giao dịch/tài khoản-tháng có quan sát**. Tỷ lệ kỳ vượt test ở margin 0/0,05/0,10/0,15 lần lượt **39,27% / 36,25% / 33,44% / 30,98%**. Các năm cho thấy dịch chuyển số tài khoản quan sát từ 1.139 (1993) lên 4.492 (1998); không quy kết riêng cho một nguyên nhân.

## T1, T2 và kết quả

T1 fit LR/RF/XGB trên train Berka; T2 dùng mô hình fit trên mô phỏng S0 **không fit lại dự báo điểm trên Berka**. Cả hai chọn θ trên validation Berka rồi chấm test; CI hiệu cặp dùng **tài khoản**. Mỗi ô dưới là WAPE ngày 20 / chi phí k=3 trên test. Đơn vị chi phí là thang mất mát giả định, **không phải tiền**.

| Margin | T1 LR | T1 RF | T1 XGB | T2 LR | T2 RF | T2 XGB |
|---|---|---|---|---|---|---|
| 0 | 0,308387 / 0,968930 | 0,275979 / 0,792165 | 0,276597 / 0,775272 | 0,341096 / 0,980299 | 0,376126 / 0,980367 | 0,374438 / 0,971372 |
| **0,05** | **0,308230 / 0,907771** | **0,275977 / 0,760410** | **0,277554 / 0,742033** | **0,344764 / 0,913113** | **0,381979 / 0,912131** | **0,398494 / 0,916834** |
| 0,10 | 0,308376 / 0,849785 | 0,277662 / 0,724614 | 0,279087 / 0,710757 | 0,348491 / 0,849877 | 0,381286 / 0,852616 | 0,383270 / 0,860698 |
| 0,15 | 0,308386 / 0,785476 | 0,278356 / 0,688134 | 0,277847 / 0,671423 | 0,352280 / 0,779381 | 0,386748 / 0,778354 | 0,387975 / 0,781687 |

Tại margin 0,05, CI 95% cặp **RF−LR**: WAPE ngày 20 **[−0,03559;−0,02894]**, chi phí **[−0,15824;−0,13808]**; **XGB−LR**: WAPE **[−0,03389;−0,02728]**, chi phí **[−0,17607;−0,15589]**. Hai mô hình cây tốt hơn LR trong phép kiểm tra T1 này, khác S0 mô phỏng. Không đổi active LR theo quyết định 012. Tiêu chí T2 so với **T1 LR**, không so từng mô hình tương ứng: ở cả bốn margin **T2 LR đạt**, **T2 RF/XGB không đạt** vì tỷ lệ WAPE ngày 20 của chúng lớn hơn 1,20; tiêu chí khá lỏng khi T1 LR kém.

Mốc ngày 10 của T1 tại margin 0,05: WAPE LR/RF/XGB **0,443502 / 0,407842 / 0,403136** (`tables/berka_results.csv`). Giao dịch thưa có thể làm dữ liệu mốc sớm kém giàu thông tin, nhưng chưa có phép thử nhân quả để khẳng định là nguyên nhân. Theo tiền dòng ra, `operation=VYBER` chiếm 77,20%, `PREVOD NA UCET` 22,20%, `VYBER KARTOU` 0,60%. Có 4.391/4.500 tài khoản thỏa định nghĩa **một khoản cùng operation, k_symbol và số tiền lặp ít nhất ba tháng liên tiếp**; giả thuyết “mô hình cây thắng vì khoản định kỳ” **chưa được kiểm chứng**.

Nguồn số: `artifacts/results/external_berka.json:margins,source_findings`, `berka_source_inspection.json`, `docs/generated/external_validation.md`. Không dùng Berka để tái định nghĩa “chi tiêu hộ gia đình có phân loại”; việc kiểm tra tính đại diện và giấy phép nguồn vẫn còn.
