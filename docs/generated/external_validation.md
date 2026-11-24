# P3 — Kiểm chứng trên dòng tiền ra tài khoản ngân hàng Berka

Nguồn số: [`external_berka.json`](../../artifacts/results/external_berka.json) (`status=ok`) và [`berka_source_inspection.json`](../../artifacts/results/berka_source_inspection.json). Đây là giao dịch của tài khoản ngân hàng Séc thập niên 1990, **không phải chi tiêu hộ gia đình có phân loại**. “Hạn mức” là đại diện nhân quả từ ba tháng trước, không phải hạn mức khách hàng đặt. Cả bốn margin đã khóa được báo cáo, không chọn lại theo kết quả.

## Dữ liệu và thiết kế

File thật có **1.056.320** giao dịch, **4.500** tài khoản, 1993–1998. Trung vị **65 giao dịch/tài khoản-năm có quan sát** và **5 giao dịch/tài khoản-tháng có quan sát**. `VYDAJ` và `VYBER` là dòng tiền ra theo kiểm tra biến động `balance`; bằng chứng và giá trị `operation` ở [data card](../data_card_berka.md). Train **1993–1996**, validation **1997**, test **1998**; sàn phân vị 10% từ train là **3.263,2 đơn vị tiền nguồn**. Sau lọc lịch sử/sàn, mỗi margin có 169.044 hàng mốc train, 127.140 validation, 175.216 test; hàng mốc test đến từ **4.375** tài khoản. Chi tiết khóa trước kết quả ở [010](../decisions/010-p3-berka-design.md) và [011](../decisions/011-p3-berka-years.md).

T1 fit mô hình trên train Berka; T2 dùng mô hình fit trên mô phỏng S0, gồm LR active, **không fit lại dự báo điểm trên Berka**. θ được chọn trên validation Berka cho từng thí nghiệm; test chỉ dùng chấm điểm. Cả hai dùng cùng đặc trưng, cấu hình mô hình, WAPE, chi phí và bootstrap cặp theo **tài khoản** của `src/ngansach`. `n_jobs=1`.

## T1/T2 theo cả bốn margin

Mỗi ô là **WAPE ngày 10 / WAPE ngày 20 / chi phí k=3**; số là điểm trên test, chưa phải so sánh có ý nghĩa thống kê. Margin **0,05** chỉ là cột mặc định đã khóa.

| Margin | T1 LR | T1 RF | T1 XGB | T2 LR | T2 RF | T2 XGB |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | 0,443649 / 0,308387 / 0,968930 | 0,407477 / 0,275979 / 0,792165 | 0,402712 / 0,276597 / 0,775272 | 0,507624 / 0,341096 / 0,980299 | 0,465732 / 0,376126 / 0,980367 | 0,459506 / 0,374438 / 0,971372 |
| **0,05** | **0,443502 / 0,308230 / 0,907771** | **0,407842 / 0,275977 / 0,760410** | **0,403136 / 0,277554 / 0,742033** | **0,511364 / 0,344764 / 0,913113** | **0,471880 / 0,381979 / 0,912131** | **0,479702 / 0,398494 / 0,916834** |
| 0,10 | 0,443644 / 0,308376 / 0,849785 | 0,410028 / 0,277662 / 0,724614 | 0,404632 / 0,279087 / 0,710757 | 0,515672 / 0,348491 / 0,849877 | 0,477328 / 0,381286 / 0,852616 | 0,473178 / 0,383270 / 0,860698 |
| 0,15 | 0,443643 / 0,308386 / 0,785476 | 0,410712 / 0,278356 / 0,688134 | 0,404094 / 0,277847 / 0,671423 | 0,520539 / 0,352280 / 0,779381 | 0,482957 / 0,386748 / 0,778354 | 0,479223 / 0,387975 / 0,781687 |

CI dưới đây là **bootstrap cặp 95% theo tài khoản**, lấy hiệu trên cùng test; hiệu âm nghĩa là phương án đầu có WAPE/chi phí thấp hơn. Mỗi ô ghi **CI WAPE ngày 20; CI chi phí k=3**.

| Margin | T1 RF−LR | T1 XGB−LR | T2 LR−T1 LR |
| --- | --- | --- | --- |
| 0 | [−0,03599; −0,02905]; [−0,18642; −0,16708] | [−0,03517; −0,02843]; [−0,20478; −0,18357] | [0,03123; 0,03418]; [0,00790; 0,01483] |
| **0,05** | **[−0,03559; −0,02894]; [−0,15824; −0,13808]** | **[−0,03389; −0,02728]; [−0,17607; −0,15589]** | **[0,03506; 0,03799]; [0,00231; 0,00845]** |
| 0,10 | [−0,03398; −0,02743]; [−0,13529; −0,11559] | [−0,03301; −0,02583]; [−0,14873; −0,12973] | [0,03847; 0,04170]; [−0,00358; 0,00363] |
| 0,15 | [−0,03335; −0,02673]; [−0,10565; −0,08847] | [−0,03377; −0,02729]; [−0,12281; −0,10543] | [0,04213; 0,04558]; [−0,00991; −0,00236] |

**Theo đúng tiêu chí 010**, ở T1 RF và XGB có WAPE ngày 20 và chi phí k=3 thấp hơn LR với CI theo tài khoản nằm hoàn toàn dưới 0 ở cả bốn margin. Đây là lợi thế **so với LR trên dòng tiền ra Berka và hạn mức đại diện**; không suy ra lợi thế trên chi tiêu hộ gia đình. T2 LR có WAPE ngày 20 cao hơn T1 LR với CI nằm trên 0 ở cả bốn margin, dù các điều kiện chuyển giao đã khóa vẫn thỏa.

## Tiêu chí chuyển giao T2 đã khóa

Điều kiện ở [010](../decisions/010-p3-berka-design.md) áp dụng **cho từng mô hình T2**: WAPE ngày 20 ≤ 1,20 × WAPE ngày 20 của **T1 LR** và chi phí k=3 ≤ chi phí k=3 của **T1 LR** +0,03. Bảng ghi **tỷ lệ WAPE / hiệu chi phí / trạng thái** so với T1 LR. Đây là ngưỡng tương đối so với T1 LR, nên có thể lỏng khi T1 LR kém; nó không chứng minh T2 tốt bằng mô hình T1 tương ứng.

| Margin | T2 LR | T2 RF | T2 XGB |
| --- | --- | --- | --- |
| 0 | 1,1061 / +0,0114 / đạt | 1,2197 / +0,0114 / không đạt | 1,2142 / +0,0024 / không đạt |
| **0,05** | **1,1185 / +0,0053 / đạt** | **1,2393 / +0,0044 / không đạt** | **1,2928 / +0,0091 / không đạt** |
| 0,10 | 1,1301 / +0,0001 / đạt | 1,2364 / +0,0028 / không đạt | 1,2429 / +0,0109 / không đạt |
| 0,15 | 1,1423 / −0,0061 / đạt | 1,2541 / −0,0071 / không đạt | 1,2581 / −0,0038 / không đạt |

**T2 LR** đạt ngưỡng đã khóa ở cả bốn margin; **T2 RF/XGB không chuyển giao được** theo ngưỡng này ở cả bốn margin vì tỷ lệ WAPE vượt 1,20. T2 LR có WAPE ngày 20 cao hơn T1 LR với CI theo tài khoản nằm trên 0, như bảng CI phía trên. Không có kết luận về chi tiêu hộ gia đình. Margin 0,05 không được chọn lại từ dữ liệu.

## Chỉ số phụ và baseline

Test có **43.804 kỳ** ở mỗi margin. Bảng ghi **chi phí k=2 / k=3 / k=5** cho các quy tắc và mô hình **T1**; θ của mô hình, ngoại suy và tỷ lệ được chọn trên validation. “Không bao giờ” không phát cảnh báo; “luôn” phát tại ngày 10 bất kể dự báo. Tỷ lệ vượt là số kỳ có dòng tiền ra cả tháng lớn hơn hạn mức đại diện.

| Margin | Kỳ vượt / tỷ lệ | Không bao giờ | Luôn ngày 10 | Ngoại suy | Tỷ lệ | T1 LR | T1 RF | T1 XGB |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 17.203 / 39,27% | 0,7855 / 1,1782 / 1,9636 | 0,8129 / 0,9157 / 1,1214 | 0,7334 / 0,9595 / 1,3352 | 0,7093 / 0,9542 / 1,3701 | 0,7141 / 0,9689 / 1,3016 | 0,6141 / 0,7922 / 1,0743 | 0,5999 / 0,7753 / 1,0518 |
| **0,05** | **15.879 / 36,25%** | **0,7250 / 1,0875 / 1,8125** | **0,8234 / 0,9164 / 1,1023** | **0,6955 / 0,9033 / 1,2701** | **0,6673 / 0,9003 / 1,2833** | **0,6570 / 0,9078 / 1,2507** | **0,5787 / 0,7604 / 1,0358** | **0,5689 / 0,7420 / 1,0170** |
| 0,10 | 14.650 / 33,44% | 0,6689 / 1,0033 / 1,6722 | 0,8339 / 0,9180 / 1,0863 | 0,6596 / 0,8494 / 1,2014 | 0,6225 / 0,8460 / 1,2033 | 0,6065 / 0,8498 / 1,1947 | 0,5421 / 0,7246 / 0,9907 | 0,5305 / 0,7108 / 0,9708 |
| 0,15 | 13.570 / 30,98% | 0,6196 / 0,9294 / 1,5489 | 0,8414 / 0,9170 / 1,0681 | 0,6238 / 0,7965 / 1,1325 | 0,5839 / 0,7925 / 1,1359 | 0,5634 / 0,7855 / 1,1375 | 0,5027 / 0,6881 / 0,9464 | 0,4929 / 0,6714 / 0,9267 |

Với **k=3**, RF và XGB có chi phí điểm thấp hơn cả “luôn” và “không bao giờ” ở **mọi margin**. LR thấp hơn “không bao giờ” ở cả bốn margin, nhưng **không thắng “luôn” tại margin 0** (0,9689 so với 0,9157); LR chỉ thấp hơn “luôn” tại 0,05; 0,10; 0,15. Ngoại suy và tỷ lệ cũng không thấp hơn “luôn” tại margin 0. Với k=2, “không bao giờ” thấp hơn “luôn” tại cả bốn margin; với k=5, “luôn” thấp hơn LR tại cả bốn margin, còn RF/XGB thấp hơn “luôn” tại cả bốn. Đây là so sánh chi phí điểm trên test; chưa có CI cặp giữa mô hình và hai chính sách tĩnh để gọi là khác biệt có ý nghĩa thống kê.

Ở margin 0,05, chi phí k=2/3/5 của **T2 LR** là 0,672724 / 0,913113 / 1,263606; JSON có chi phí T2 của cả ba mô hình ở mọi margin.

Tại ngày 20, Brier/ECE10 của LR từ phần dư validation: T1 **0,12453 / 0,05209**, T2 **0,13080 / 0,05715**. Độ phủ khoảng LR gốc 80%/90%: T1 **0,80077 / 0,90113**, T2 **0,80009 / 0,90216**. Đây là độ phủ chung sau hiệu chuẩn trên validation Berka, không bảo đảm độ phủ có điều kiện hay khi không có nhãn validation; JSON có cả bốn mốc.

## Kết quả có thể do bản chất dữ liệu

Theo số tiền ghi nợ, `operation=VYBER` (rút tiền) chiếm **77,20%**, `PREVOD NA UCET` (chuyển đi) **22,20%**, `VYBER KARTOU` **0,60%**. `k_symbol` rỗng hoặc chỉ có khoảng trắng chiếm **80,84%**; `SIPO` **16,45%**, `UVER` **1,82%**, `POJISTNE` **0,80%**, các nhóm khác dưới 0,1%. Theo định nghĩa mô tả **cùng tài khoản, operation, k_symbol và số tiền đúng bằng nhau trong ít nhất ba tháng liên tiếp**, có **4.391/4.500** tài khoản có ít nhất một khoản ghi nợ lặp hằng tháng. Đây là dấu hiệu của cấu trúc định kỳ, không phải phép chứng minh nguyên nhân RF/XGB thắng LR. Câu “mô hình cây thắng do các khoản chi định kỳ” vẫn là **giả thuyết chưa kiểm chứng**.

| Năm | Tài khoản có giao dịch | Trung vị giao dịch/tài khoản-tháng có quan sát | Tỷ lệ kỳ vượt: margin 0 / 0,05 / 0,10 / 0,15 |
| --- | ---: | ---: | --- |
| 1993 | 1.139 | 3 | chưa đủ 12 tháng lịch sử để chấm |
| 1994 | 1.578 | 5 | 44,28% / 40,25% / 36,42% / 33,28% |
| 1995 | 2.239 | 6 | 42,43% / 38,86% / 35,66% / 32,75% |
| 1996 | 3.602 | 5 | 41,80% / 38,27% / 34,87% / 32,07% |
| 1997 | 4.496 | 6 | 41,86% / 38,67% / 35,50% / 32,52% |
| 1998 | 4.492 | 6 | 39,27% / 36,25% / 33,44% / 30,98% |

Từ giai đoạn train đến test, số tài khoản có giao dịch tăng mạnh (1993: 1.139; 1996: 3.602; test 1998: 4.492); trung vị giao dịch/tháng có quan sát tăng từ 3 lên 5–6. Ở margin 0,05, tỷ lệ kỳ vượt của các hàng đủ điều kiện giảm từ **40,25% năm 1994** xuống **36,25% năm 1998**. Đây là dịch chuyển phân phối quan sát được, không tách được ảnh hưởng của mở rộng số tài khoản, hành vi hay lọc lịch sử/sàn. Giao dịch thưa (trung vị toàn kỳ **5**/tài khoản-tháng có quan sát) có thể làm mốc ngày 10 thiếu tín hiệu lũy kế; điều đó chưa được kiểm chứng là nguyên nhân WAPE cao hơn. Dòng tiền ra không có nhóm hàng chi tiêu; ngân sách chỉ là đại diện. File không có ngày nhập riêng nên không đo được độ trễ nhập thật. Người dùng tự kiểm tra điều khoản nguồn trước khi dùng hoặc phân phối dữ liệu.
