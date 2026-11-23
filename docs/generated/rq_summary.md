# Tóm tắt nghiên cứu P2 và P2b

Nguồn số: [`e1_ablation.json`](../../artifacts/results/e1_ablation.json), [`e1_multiseed.json`](../../artifacts/results/e1_multiseed.json), [`e2_scenarios.json`](../../artifacts/results/e2_scenarios.json), [`e3_probabilistic.json`](../../artifacts/results/e3_probabilistic.json), [`e4_robustness.json`](../../artifacts/results/e4_robustness.json), [`select_active.json`](../../artifacts/results/select_active.json). Tất cả là dữ liệu mô phỏng: **chỉ áp dụng cho các kịch bản đã tạo**. S1–S3 là giả định bổ sung do đề tài đặt ra, không phải dữ liệu thực tế.

## E1 — Loại hạn mức khỏi mô hình

A0 dùng chuẩn hóa theo hạn mức; A1 dùng trung bình chi của ba tháng trước; A2 như A1 nhưng bỏ các đặc trưng lịch sử tường minh. A2 vẫn cần trung bình ba tháng làm mẫu số, nên chưa phải mô hình chỉ dùng dữ liệu trong tháng theo nghĩa tuyệt đối. A0 khớp `env_baseline` của [`reproduction.json`](../../artifacts/results/reproduction.json): WAPE trong ±1e-6 và chi phí k=3 bằng đúng. `legacy_reference` chỉ là đối chiếu lịch sử.

Ở ngày 20, hiệu WAPE của LR A1−A0 là −0,000964 (CI bootstrap theo hộ 95%: [−0,002234; 0,000224]); bằng chứng chưa đủ để nói A1 cải thiện. LR A2−A0 là −0,001947 (CI [−0,003148; −0,000709]); XGB A2−A0 là −0,002700 (CI [−0,004714; −0,000434]); RF A2−A0 là 0,000116 (CI [−0,002129; 0,002405]). Các hiệu này chỉ phản ánh một seed S0. Bảng đầy đủ WAPE, MAE, chi phí và các CI ở JSON E1.

**P2b, 20 seed S0 (200–219), σ=0,12:** WAPE ngày 20 trung bình ± độ lệch chuẩn:

| Mô hình | A0 | A1 | A2 |
| --- | --- | --- | --- |
| LR | 0,051035 ± 0,001883 | 0,051726 ± 0,001899 | 0,051256 ± 0,001884 |
| RF | 0,051753 ± 0,001933 | 0,052891 ± 0,001901 | 0,052845 ± 0,002083 |
| XGB | 0,051643 ± 0,002048 | 0,052399 ± 0,001735 | 0,050949 ± 0,001905 |

Hiệu cặp A1−A0 ngày 20 đều **dương**: LR +0,000691 (CI theo hộ [0,000425; 0,000972], A1 thắng 1/20 seed), RF +0,001138 (CI [0,000703; 0,001576], thắng 3/20), XGB +0,000756 (CI [0,000295; 0,001176], thắng 3/20). A1 không cải thiện WAPE trong lưới này. A2−A0 của XGB là −0,000694 (CI [−0,001135; −0,000223], thắng 14/20 seed), nhưng **chi phí k=3 tăng** +0,013563 (CI [0,006311; 0,020562]); với LR, hiệu WAPE A2−A0 là +0,000221 (CI [−0,000051; 0,000513]), chưa rõ hơn kém. JSON E1 nhiều seed ghi cả hiệu và CI của ba mô hình ở bốn mốc, chi phí, số lần thắng theo điểm và theo CI. Đây là bootstrap theo hộ **có điều kiện trên 20 seed cố định**, không ngoại suy sang mọi bộ sinh hay dữ liệu thực.

MAE ngày 20 của LR trung bình ± độ lệch chuẩn lần lượt là A0 **572.470 ± 26.510 ₫**, A1 **580.262 ± 27.832 ₫**, A2 **575.006 ± 27.795 ₫**; hiệu cặp A1−A0 là **+7.792 ₫** (CI [4.862; 10.852 ₫]), A2−A0 là **+2.536 ₫** (CI [−600; 5.512 ₫]). JSON E1 nhiều seed có MAE và CI cho mọi mô hình/mốc; MAE được khôi phục đúng từ WAPE và tổng chi test lưu trong checkpoint, đã đối chiếu với phép tính trực tiếp ở seed 200.

## E2 — Kịch bản khó

Ở S0 ngày 20, WAPE LR 0,05485, RF 0,05585, XGB 0,05750; RF−LR có CI [−0,000397; 0,00235], nên chưa có bằng chứng RF tốt hơn. XGB−LR có CI [0,000896; 0,00412], tức XGB kém hơn LR ở phép so này.

Ở S1, RF−LR ngày 20 là −0,01774 (CI [−0,02270; −0,01309]); XGB−LR là −0,01461 (CI [−0,01925; −0,00990]). Mô hình cây cải thiện WAPE trong kịch bản dồn chi theo ngày này, nhưng chưa suy ra cải thiện chi phí cảnh báo. Ở S3, RF−LR có CI [−0,00285; 0,00166], XGB−LR có CI [−0,000929; 0,00419]: chưa kết luận hơn kém. Kết quả theo từng seed và chỉ số chi phí ở JSON E2.

## E3 — Xác suất và khoảng dự báo

Tất cả mô hình dùng cùng đặc trưng, chia tập thời gian; chỉ validation dùng để hiệu chuẩn và chọn ngưỡng. Brier/ECE 10 nhóm trên test:

| Mốc | Conformal-LR | Logistic+Platt | HistGB+isotonic | Độ phủ 80% / 90% của Conformal-LR |
| --- | --- | --- | --- | --- |
| 10 | 0,1431 / 0,0255 | 0,1400 / 0,0379 | 0,1524 / 0,0269 | 0,7888 / 0,8975 |
| 15 | 0,1117 / 0,0341 | 0,1081 / 0,0326 | 0,1182 / 0,0217 | 0,7713 / 0,8938 |
| 20 | 0,0822 / 0,0199 | 0,0810 / 0,0385 | 0,0859 / 0,0119 | 0,7888 / 0,8800 |
| 25 | 0,0469 / 0,0266 | 0,0483 / 0,0356 | 0,0513 / 0,0210 | 0,7988 / 0,8700 |

Độ phủ ngày 20 có CI bootstrap theo hộ: mức 80% [0,7513; 0,8200], mức 90% [0,8506; 0,9050]. JSON E3 ghi CI cho Brier, log-loss, ROC-AUC, ECE, độ phủ ở cả bốn mốc và dữ liệu đường hiệu chuẩn. Ở k=3, ngưỡng Bayes xấp xỉ p*=0,25 cho Conformal-LR có chi phí 0,26875; ngưỡng chọn trên validation p*=0,41 có chi phí 0,19875; θ của LR điểm có chi phí 0,215. Riêng JSON E3 chưa có CI cặp cho hiệu chi phí giữa chính sách; P2b bổ sung phép so cặp trên E4, xem dưới đây.

**Chẩn đoán P2b mốc 25:** hiệu chuẩn dùng 800 dự báo validation; độ phủ 90% chung trên test là 0,8700 (CI theo hộ [0,8418; 0,8975]). Chia 800 dự báo test thành 10 thập phân vị, mỗi nhóm có 80 dòng: nhóm thấp nhất phủ 0,9625 (CI [0,9231; 1,0000]), nhóm cao nhất phủ 0,6875 (CI [0,5789; 0,7962]). Độ lệch chuẩn phần dư validation ở hai nhóm tương ứng là khoảng 0,329 và 1,111 triệu đồng; mỗi nhóm có 94 và 66 dòng validation. Mẫu hình này **phù hợp với sai số dị phương** và độ phủ có điều kiện không đều; cỡ mẫu của từng nhóm cũng làm CI rộng hơn. Phân nhóm chỉ để chẩn đoán, không đổi phương pháp, không chứng minh duy nhất nguyên nhân. Xem `day25_coverage_diagnostic` trong JSON E3 và [`e3_day25_deciles.png`](../../artifacts/figures/e3_day25_deciles.png).

## E4 — Độ vững quick và E5

Lưới quick hoàn tất 18 ô: seed 200–202 × σ 0,08/0,12/0,18 × S0/S1. Lưới đầy đủ giữ nguyên 240 ô, **chưa chạy trong sandbox**. Ở S1, RF và XGB có WAPE ngày 20 thấp hơn LR trong 9/9 ô mỗi mô hình; 9/9 CI bootstrap theo hộ mỗi mô hình nằm dưới 0. Ở S0, không ô nào có CI chứng minh RF hoặc XGB tốt hơn LR. Chi phí k=3 thay đổi theo σ và mô hình; chưa có kết luận nhất quán. JSON E4 chứa trung bình, độ lệch chuẩn, số lần thắng và từng CI theo ô. Đây chỉ là thăm dò quick, chưa thay thế lưới đầy đủ.

P2b thêm trong từng ô E4 hiệu chi phí cặp xác suất−θ của **cùng mô hình** cho k=2/3/5, độ phủ 80%/90% và Brier/ECE ở cả bốn mốc. Ví dụ với LR, hiệu chi phí k=3 trung bình trên ba seed quick và CI bootstrap theo hộ:

| Kịch bản | σ=0,08 | σ=0,12 | σ=0,18 |
| --- | --- | --- | --- |
| S0 | −0,00917 [−0,02375; 0,00500] | −0,00167 [−0,02417; 0,02043] | −0,00208 [−0,01667; 0,01292] |
| S1 | −0,01333 [−0,02917; 0,00458] | −0,02542 [−0,04083; −0,01000] | −0,02208 [−0,03917; −0,00458] |

Các CI S0 đều chứa 0. Đây là **quick**, không dùng để chọn chính sách sản phẩm theo [`quyết định 006`](../decisions/006-alert-policy-selection.md). Trong lưới đầy đủ còn **222 ô chưa chạy**: S0/S1 với seed 203–219 ở cả ba σ (102 ô), và S2/S3 với seed 200–219 ở cả ba σ (120 ô).

E5 có trạng thái `WAITING_FULL_E4` trong JSON. Chưa tạo `active.joblib`/`active.json`, chưa chọn mô hình sản phẩm. Quy tắc chọn đã cố định ở [`005-p2-active-model-selection.md`](../decisions/005-p2-active-model-selection.md).

## Kiểm toán I-03, I-07, I-08

- **I-03:** đã có đối chứng A0/A1/A2 trên 20 seed S0. A1 có WAPE ngày 20 và chi phí k=3 cao hơn A0 với CI cặp nằm trên 0; A2 của XGB giảm WAPE nhưng tăng chi phí. A2 còn dùng lịch sử gián tiếp qua mẫu số avg3. Chưa có đối chứng dữ liệu thực.
- **I-07:** kết luận cũ rằng phi tuyến nói chung có lợi thế không được giữ. S0 không cho thấy RF tốt hơn LR, XGB kém hơn LR ở ngày 20; S1 quick cho thấy lợi thế WAPE có điều kiện, chưa chứng minh chi phí tốt hơn qua S0–S3 đầy đủ.
- **I-08:** E3 ghi số ngày dẫn, báo sai, bỏ sót; E4 P2b thêm CI cặp cho xác suất−θ. Quick S0 không đạt điều kiện ưu thế CI, S2/S3 chưa chạy; chính sách khuyến nghị vẫn chờ lưới đầy đủ và mặc định θ theo quyết định 006. Chưa có bằng chứng thống kê rằng học máy cảnh báo sớm hơn quy tắc đơn giản; phát biểu cũ chưa được xác nhận.
