# Tóm tắt nghiên cứu P2c

Nguồn số: [`e1_ablation.json`](../../artifacts/results/e1_ablation.json), [`e1_multiseed.json`](../../artifacts/results/e1_multiseed.json), [`e2_scenarios.json`](../../artifacts/results/e2_scenarios.json), [`e3_probabilistic.json`](../../artifacts/results/e3_probabilistic.json), [`e4_robustness.json`](../../artifacts/results/e4_robustness.json), [`p2c_seed_analysis.json`](../../artifacts/results/p2c_seed_analysis.json), [`e6_normalized_conformal.json`](../../artifacts/results/e6_normalized_conformal.json), [`select_active.json`](../../artifacts/results/select_active.json). Tất cả là dữ liệu mô phỏng: **chỉ áp dụng cho các kịch bản đã tạo**. S1–S3 là giả định bổ sung do đề tài đặt ra, không phải dữ liệu thực tế.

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

**Phân tích theo seed P2c:** CI bootstrap 95% lấy mẫu lại 20 seed, B=2000, ghi cạnh CI theo hộ ở trên. Với XGB A2−A0, WAPE ngày 20 là −0,000694, CI theo seed [−0,001215; −0,000179], A2 thắng 14/20 seed; kiểm định dấu hai phía p=0,115. Chi phí k=3 của A2−A0 là +0,013563, CI theo seed [0,005125; 0,022253]. Các mô hình, mốc, MAE và p-value khác nằm trong `p2c_seed_analysis.json`. CI theo seed mô tả độ biến thiên giữa các seed mô phỏng, không thay thế CI theo hộ và không đổi quyết định 005/006.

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

## E4 — Độ vững trên lưới đầy đủ

Đã chạy **240/240 ô**: 20 seed (200–219) × 3 σ (0,08/0,12/0,18) × 4 kịch bản. Bảng là trung bình ± độ lệch chuẩn trên 60 ô mỗi kịch bản; cột thắng LR lần lượt là WAPE ngày 20 và chi phí k=3, tính theo điểm từng ô. Mọi CI bootstrap theo hộ nằm trong `e4_robustness.json`; CI bootstrap theo seed và kiểm định dấu nằm trong `p2c_seed_analysis.json`.

| Kịch bản | Mô hình | WAPE ngày 20 | Chi phí k=3 | Thắng LR (WAPE / chi phí, trên 60 ô) |
| --- | --- | ---: | ---: | ---: |
| S0 | LR | 0,050981 ± 0,002392 | 0,193229 ± 0,026410 | — |
| S0 | RF | 0,051640 ± 0,002434 | 0,204271 ± 0,029458 | 13 / 13 |
| S0 | XGB | 0,051765 ± 0,002477 | 0,203625 ± 0,030817 | 9 / 17 |
| S1 | LR | 0,081291 ± 0,006255 | 0,241833 ± 0,024933 | — |
| S1 | RF | 0,063899 ± 0,006604 | 0,208875 ± 0,020659 | 60 / 52 |
| S1 | XGB | 0,065417 ± 0,006848 | 0,212417 ± 0,021288 | 60 / 54 |
| S2 | LR | 0,051453 ± 0,002354 | 0,190917 ± 0,028402 | — |
| S2 | RF | 0,052130 ± 0,002501 | 0,200917 ± 0,033379 | 10 / 17 |
| S2 | XGB | 0,052453 ± 0,002450 | 0,202875 ± 0,029463 | 9 / 14 |
| S3 | LR | 0,071915 ± 0,004507 | 0,280896 ± 0,033928 | — |
| S3 | RF | 0,072343 ± 0,004039 | 0,294104 ± 0,041526 | 23 / 13 |
| S3 | XGB | 0,073023 ± 0,003908 | 0,299854 ± 0,046657 | 15 / 10 |

Ở S1, RF−LR về WAPE ngày 20 có CI theo seed lần lượt [−0,019413; −0,017536], [−0,018949; −0,016977], [−0,016769; −0,014670] theo ba σ; RF thắng 20/20 seed ở mỗi mức và các CI theo hộ của 20 ô đều dưới 0. Đây là lợi thế **trong S1**, không phải kết luận phi tuyến luôn tốt hơn. Các chênh lệch chi phí k=3 và chỉ số độ phủ/Brier/ECE theo mốc ở hai JSON E4/P2c.

## E5 — Mô hình và chính sách cảnh báo

Theo [`quyết định 005`](../decisions/005-p2-active-model-selection.md), LR có chi phí k=3 trung bình thấp nhất trên 240 ô: **0,226719**; RF 0,227042, XGB 0,229693. E5 chọn LR. Chênh RF−LR là 0,000323, sai số chuẩn cặp 0,001843; LR vẫn là lựa chọn đơn giản nhất. `active.joblib` và `active.json` được tạo từ train+validation S0 sau bước chọn; đây là mô hình dự kiến cho sản phẩm, chưa phải kiểm chứng trên dữ liệu thực.

Theo [`quyết định 006`](../decisions/006-alert-policy-selection.md), chính sách khuyến nghị vẫn là **θ**. Bảng dưới là hiệu chi phí k=3 **xác suất−θ** của LR. CI hộ là bootstrap cặp theo hộ, CI seed là bootstrap cặp theo 20 seed (B=2000); số thắng là số seed có hiệu âm. Các hiệu âm theo điểm không tự đủ để đổi chính sách.

| Kịch bản | σ | Hiệu trung bình | CI 95% theo hộ | CI 95% theo seed | Seed thắng / 20; p dấu |
| --- | ---: | ---: | ---: | ---: | ---: |
| S0 | 0,08 | −0,00688 | [−0,01219; −0,00138] | [−0,01300; −0,00025] | 16; 0,012 |
| S0 | 0,12 | −0,00512 | [−0,01063; 0,00044] | [−0,01150; 0,00125] | 12; 0,143 |
| S0 | 0,18 | −0,00925 | [−0,01381; −0,00387] | [−0,01544; −0,00344] | 12; 0,359 |
| S1 | 0,08 | −0,02100 | [−0,02819; −0,01394] | [−0,03169; −0,01150] | 15; 0,008 |
| S1 | 0,12 | −0,02025 | [−0,02657; −0,01350] | [−0,03019; −0,01063] | 15; 0,041 |
| S1 | 0,18 | −0,01825 | [−0,02525; −0,01200] | [−0,02669; −0,01131] | 17; 0,003 |
| S2 | 0,08 | −0,00931 | [−0,01481; −0,00344] | [−0,01456; −0,00388] | 15; 0,008 |
| S2 | 0,12 | −0,00963 | [−0,01475; −0,00481] | [−0,01550; −0,00356] | 15; 0,041 |
| S2 | 0,18 | −0,00644 | [−0,01125; −0,00137] | [−0,01269; −0,00037] | 13; 0,263 |
| S3 | 0,08 | −0,01075 | [−0,01737; −0,00450] | [−0,01725; −0,00538] | 16; 0,004 |
| S3 | 0,12 | −0,00950 | [−0,01582; −0,00312] | [−0,01725; −0,00106] | 13; 0,263 |
| S3 | 0,18 | −0,00256 | [−0,00750; 0,00212] | [−0,00725; 0,00194] | 12; 0,359 |

S0 chỉ đạt 2/3 σ, S1 đạt 3/3; S2 đạt 3/3 nhưng S3 σ=0,18 **không thỏa** điều kiện không tệ hơn vì CI hộ cắt 0. Quy tắc 006 vì vậy giữ θ. Giá trị `p_star3_recommended` vẫn lưu để nghiên cứu, không làm chính sách sản phẩm.

## E6 — Khoảng dự báo Conformal-LR chuẩn hóa

Đã chạy 20/20 seed S0, σ=0,12 theo [`quyết định 007`](../decisions/007-p2c-supplements.md). Bảng là độ phủ chung trung bình qua 20 seed của bản gốc → bản chuẩn hóa. Cả tám độ phủ chuẩn hóa cách danh nghĩa không quá 0,03.

| Mốc | Độ phủ 80% gốc → chuẩn hóa | Độ phủ 90% gốc → chuẩn hóa |
| --- | ---: | ---: |
| 10 | 0,7883 → 0,8027 | 0,8882 → 0,9001 |
| 15 | 0,7891 → 0,8020 | 0,8895 → 0,9010 |
| 20 | 0,7858 → 0,8003 | 0,8909 → 0,8986 |
| 25 | 0,7833 → 0,8026 | 0,8912 → 0,8974 |

Ở thập phân vị dự báo cao nhất của ngày 25, độ phủ 90% tăng từ **0,6425 lên 0,9025** (hiệu +0,2600 ≥ 0,10). E6 đạt cả hai điều kiện nên khoảng chuẩn hóa được ghi vào `active.json`; dự báo điểm LR và chính sách θ giữ nguyên. Đây là đánh giá trên dữ liệu mô phỏng; cùng validation dùng để fit thang sai số và phân vị nên **không khẳng định bảo đảm độ phủ hình thức**, nhất là sau khi mô hình điểm được refit train+validation.

## Kiểm toán I-03, I-07, I-08

- **I-03:** A0/A1/A2 đã đối chứng trên 20 seed S0; A1 làm WAPE ngày 20 và chi phí k=3 cao hơn A0 theo CI hộ. A2 của XGB giảm WAPE ngày 20 theo cả CI hộ và seed nhưng tăng chi phí k=3; kiểm định dấu WAPE theo seed p=0,115. A2 vẫn dùng lịch sử gián tiếp qua avg3. Chưa có đối chứng dữ liệu thực.
- **I-07:** S1 cho lợi thế WAPE của RF/XGB so với LR có điều kiện; S0/S2/S3 không biện minh kết luận phi tuyến luôn tốt hơn. E5 chọn LR trên chi phí trung bình toàn lưới theo 005.
- **I-08:** E4 đầy đủ cho thấy chính sách xác suất của LR chưa đạt điều kiện 006 ở S3 σ=0,18, nên giữ θ. Điều này không xác nhận phát biểu cũ rằng học máy cảnh báo sớm hơn hai quy tắc đơn giản; cần đối chiếu trực tiếp thời gian dẫn và CI cặp trước khi đưa kết luận ấy.
