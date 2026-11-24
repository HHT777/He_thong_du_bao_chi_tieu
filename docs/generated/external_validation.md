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

Điều kiện ở [010](../decisions/010-p3-berka-design.md): WAPE ngày 20 của T2 LR ≤ 1,20 × T1 LR và chi phí k=3 của T2 LR ≤ T1 LR + 0,03. **Cả bốn margin đều đạt**: WAPE T2/T1 lần lượt khoảng 1,106 / 1,119 / 1,130 / 1,142; hiệu chi phí lần lượt +0,01137 / +0,00534 / +0,00009 / −0,00610. Vì vậy T2 **“chuyển giao được theo ngưỡng định trước” trên đại diện Berka**, nhưng dự báo điểm vẫn kém LR huấn luyện trực tiếp, và không có kết luận về hộ gia đình. Margin 0,05 không được chọn lại từ dữ liệu.

## Chỉ số phụ và baseline

Ở margin mặc định 0,05, chi phí k=2/3/5 của T1 LR là **0,657018 / 0,907771 / 1,250731**; T1 RF **0,578669 / 0,760410 / 1,035796**; T1 XGB **0,568921 / 0,742033 / 1,016985**. T2 LR tương ứng **0,672724 / 0,913113 / 1,263606**. JSON có đủ chi phí các margin và các baseline `linear`, `ratio`, `never`, `always`; không gọi baseline nào tốt hơn LR nếu chưa đối chiếu CI cặp.

Tại ngày 20, Brier/ECE10 của LR từ phần dư validation: T1 **0,12453 / 0,05209**, T2 **0,13080 / 0,05715**. Độ phủ khoảng LR gốc 80%/90%: T1 **0,80077 / 0,90113**, T2 **0,80009 / 0,90216**. Đây là độ phủ chung sau hiệu chuẩn trên validation Berka, không bảo đảm độ phủ có điều kiện hay khi không có nhãn validation; JSON có cả bốn mốc.

## Kết quả có thể do bản chất dữ liệu

Trung vị chỉ **5 giao dịch/tài khoản-tháng có quan sát**, nên ở mốc sớm có thể chưa có nhiều tín hiệu lũy kế. Điều này **có thể** góp phần làm WAPE ngày 10 cao hơn ngày 20, nhưng phép so này không tách được ảnh hưởng của số giao dịch khỏi mô hình, mùa vụ hay đại diện hạn mức. T1 RF/XGB vẫn học được khác biệt so với LR theo CI trên dữ liệu này; không thể nói “mô hình không có gì để học”. Dòng tiền ra gồm chuyển khoản/rút tiền và giao dịch định kỳ, không có nhóm hàng chi tiêu; ngân sách chỉ là đại diện. File không có ngày nhập riêng nên không đo được độ trễ nhập thật. Người dùng tự kiểm tra điều khoản nguồn trước khi dùng hoặc phân phối dữ liệu.
