# Tóm tắt nghiên cứu P2c

Nguồn số: [`e1_ablation.json`](../../artifacts/results/e1_ablation.json), [`e1_multiseed.json`](../../artifacts/results/e1_multiseed.json), [`e2_scenarios.json`](../../artifacts/results/e2_scenarios.json), [`e3_probabilistic.json`](../../artifacts/results/e3_probabilistic.json), [`e4_robustness.json`](../../artifacts/results/e4_robustness.json), [`p2c_seed_analysis.json`](../../artifacts/results/p2c_seed_analysis.json), [`e6_normalized_conformal.json`](../../artifacts/results/e6_normalized_conformal.json), [`e7_outside_s0_coverage.json`](../../artifacts/results/e7_outside_s0_coverage.json), [`select_active.json`](../../artifacts/results/select_active.json). Tất cả là dữ liệu mô phỏng: **chỉ áp dụng cho các kịch bản đã tạo**. S1–S3 là giả định bổ sung do đề tài đặt ra, không phải dữ liệu thực tế.

## E1 — Loại hạn mức khỏi mô hình

A0 dùng chuẩn hóa theo hạn mức; A1 dùng trung bình chi của ba tháng trước; A2 như A1 nhưng bỏ các đặc trưng lịch sử tường minh. A2 vẫn cần trung bình ba tháng làm mẫu số, nên chưa phải mô hình chỉ dùng dữ liệu trong tháng theo nghĩa tuyệt đối. A0 khớp `env_baseline` của [`reproduction.json`](../../artifacts/results/reproduction.json): WAPE trong ±1e-6 và chi phí k=3 bằng đúng. `legacy_reference` chỉ là đối chiếu lịch sử.

Ở ngày 20, hiệu WAPE của LR A1−A0 là −0,000964 (CI bootstrap theo hộ 95%: [−0,002234; 0,000224]); bằng chứng chưa đủ để nói A1 cải thiện. LR A2−A0 là −0,001947 (CI [−0,003148; −0,000709]); XGB A2−A0 là −0,002700 (CI [−0,004714; −0,000434]); RF A2−A0 là 0,000116 (CI [−0,002129; 0,002405]). Các hiệu này chỉ phản ánh **một seed S0**, nên nhận định LR/XGB A2 cải thiện chưa vững qua seed; xem kiểm định dấu 20 seed bên dưới. Bảng đầy đủ WAPE, MAE, chi phí và các CI ở JSON E1.

**P2b, 20 seed S0 (200–219), σ=0,12:** WAPE ngày 20 trung bình ± độ lệch chuẩn:

| Mô hình | A0 | A1 | A2 |
| --- | --- | --- | --- |
| LR | 0,051035 ± 0,001883 | 0,051726 ± 0,001899 | 0,051256 ± 0,001884 |
| RF | 0,051753 ± 0,001933 | 0,052891 ± 0,001901 | 0,052845 ± 0,002083 |
| XGB | 0,051643 ± 0,002048 | 0,052399 ± 0,001735 | 0,050949 ± 0,001905 |

Hiệu cặp WAPE ngày 20 và bằng chứng theo **hai đơn vị bootstrap khác nhau**:

| So sánh | Mô hình | Hiệu trung bình | CI 95% theo hộ | CI 95% theo seed | Thắng / 20; p dấu hai phía |
| --- | --- | ---: | ---: | ---: | ---: |
| A1−A0 | LR | +0,000691 | [0,000425; 0,000972] | [0,000464; 0,000905] | 1; 0,000040 |
| A1−A0 | RF | +0,001138 | [0,000703; 0,001576] | [0,000694; 0,001569] | 3; 0,002577 |
| A1−A0 | XGB | +0,000756 | [0,000295; 0,001176] | [0,000376; 0,001112] | 3; 0,002577 |
| A2−A0 | LR | +0,000221 | [−0,000051; 0,000513] | [−0,000016; 0,000474] | 6; 0,115318 |
| A2−A0 | RF | +0,001092 | [0,000617; 0,001548] | [0,000645; 0,001527] | 2; 0,000402 |
| A2−A0 | XGB | −0,000694 | [−0,001135; −0,000223] | [−0,001215; −0,000179] | 14; 0,115318 |

A1 có WAPE cao hơn A0 trong lưới này theo cả CI và kiểm định dấu. XGB A2 có **WAPE trung bình thấp hơn**, nhưng kết luận cải thiện **chưa vững theo kiểm định dấu trên seed** (14/20, p=0,115318), dù hai CI bootstrap nằm dưới 0. LR A2 chưa rõ hơn kém. CI theo hộ có điều kiện trên 20 seed cố định; CI theo seed đo biến thiên giữa các seed mô phỏng, không ngoại suy sang dữ liệu thực.

MAE ngày 20 của LR trung bình ± độ lệch chuẩn lần lượt là A0 **572.470 ± 26.510 ₫**, A1 **580.262 ± 27.832 ₫**, A2 **575.006 ± 27.795 ₫**. Hiệu A1−A0 là **+7.792 ₫**, CI hộ [4.862; 10.852 ₫], CI seed [5.307; 10.175 ₫], p dấu=0,000040; A2−A0 là **+2.536 ₫**, CI hộ [−600; 5.512 ₫], CI seed [−277; 5.222 ₫], p=0,115318, nên chưa vững. MAE được khôi phục từ WAPE và tổng chi test lưu trong checkpoint, đã đối chiếu với phép tính trực tiếp ở seed 200.

**Chi phí k=3 của XGB A2−A0** tăng +0,013563: CI hộ [0,006311; 0,020562], CI seed [0,005125; 0,022253], A2 thắng 4 seed, thua 15, hòa 1, p dấu=0,019211. A1−A0 cũng tăng chi phí ở cả LR/RF/XGB: p dấu lần lượt 0,000402 / 0,041389 / 0,000402; CI theo hộ và seed cho mọi mô hình/mốc nằm trong hai JSON E1/P2c. Phân tích mức seed chỉ để báo cáo, không đổi quyết định 005/006.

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

Đã chạy **240/240 ô**: 20 seed (200–219) × 3 σ (0,08/0,12/0,18) × 4 kịch bản. Bảng là trung bình ± độ lệch chuẩn trên 60 ô mỗi kịch bản; cột thắng LR lần lượt là WAPE ngày 20 và chi phí k=3, tính theo điểm từng ô. **Số lần thắng chỉ mô tả**, không tự cho phép kết luận hơn kém; CI bootstrap theo hộ từng ô nằm trong `e4_robustness.json`, CI theo seed và p-value của từng nhóm kịch bản/σ nằm trong `p2c_seed_analysis.json`.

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

Ở S1, mỗi hàng dưới ghi hiệu WAPE ngày 20 so với LR. CI **theo hộ** của từng ô được lưu trong 20 checkpoint và cả 20/20 CI có cận trên dưới 0; CI **theo seed** và p kiểm định dấu hai phía đặt cạnh đó. RF/XGB thắng 20/20 seed ở cả ba σ; p dấu chính xác mỗi hàng là 0,0000019. Đây là lợi thế **trong S1**, không suy ra phi tuyến luôn tốt hơn.

| S1, σ | Mô hình−LR | Hiệu WAPE trung bình | CI hộ dưới 0 | CI 95% theo seed | p dấu |
| --- | --- | ---: | ---: | ---: | ---: |
| 0,08 | RF | −0,018520 | 20/20 | [−0,019413; −0,017536] | 0,0000019 |
| 0,08 | XGB | −0,017274 | 20/20 | [−0,018032; −0,016468] | 0,0000019 |
| 0,12 | RF | −0,017946 | 20/20 | [−0,018949; −0,016977] | 0,0000019 |
| 0,12 | XGB | −0,016188 | 20/20 | [−0,017007; −0,015385] | 0,0000019 |
| 0,18 | RF | −0,015709 | 20/20 | [−0,016769; −0,014671] | 0,0000019 |
| 0,18 | XGB | −0,014161 | 20/20 | [−0,014978; −0,013319] | 0,0000019 |

Chi phí k=3 cũng thấp hơn LR theo điểm trong 52/60 ô RF và 54/60 ô XGB tại S1, nhưng số đếm gộp ba σ không phải kiểm định. Theo từng σ, p dấu RF lần lượt 0,041389 / 0,002577 / 0,0000019, XGB 0,019211 / 0,000040 / 0,0000019; CI seed và CI hộ từng ô nằm trong hai JSON. S0/S2/S3 không cho một lợi thế WAPE nhất quán cho mô hình cây: ví dụ RF−LR ở S3 σ=0,18 có CI seed [−0,001103; 0,000110], p=0,503442 và chỉ 2/20 CI hộ từng ô dưới 0, nên nhận định hơn LR ở nhóm này **chưa vững**.

**Provenance E4:** 240 checkpoint cùng `git_sha=3f46b961af2de199f8ae06da5867532755cced73` (`feat(research): add P2b paired policy and multiseed diagnostics`), còn JSON tổng hợp ghi `git_sha=860d5dc587e7b5906df99814068b01a76307163c` là commit lúc tổng hợp. Vì vậy hai loại JSON **không cùng SHA**; quy ước tham chiếu của checkpoint được ghi ở [quyết định 008](../decisions/008-e4-cell-provenance.md). Từ commit tham chiếu đến lúc tổng hợp, `experiments/e1_multiseed.py` thêm MAE, `experiments/e3_probabilistic.py` thêm CI độ phủ theo thập phân vị, `experiments/e4_robustness.py` chỉ thêm kiểm tra provenance và trường `execution_git_sha`, `experiments/select_active.py` ghi mặc định θ khi thiếu lưới. Các thay đổi này không đổi sinh dữ liệu, huấn luyện, dự báo hay chấm điểm E4. Sau commit tổng hợp, `experiments/e6_normalized_conformal.py`, `experiments/e7_outside_s0_coverage.py`, `experiments/p2c_seed_analysis.py`, `experiments/select_active.py` và `src/ngansach/forecast_service.py` được thêm/sửa để phân tích và dùng khoảng chuẩn hóa; mã tính toán E4 vẫn không đổi. Kết quả E4 không được hiểu là đã chạy trên HEAD hiện tại.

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

## Độ phủ ngoài S0 — E7

E7 giữ **nguyên mô hình LR trong `active.joblib`** cho cả 60 ô S1–S3 (20 seed 200–219, σ=0,12). Hai khoảng gốc/chuẩn hóa chỉ được hiệu chuẩn lại trên validation của chính kịch bản; test dùng để chấm. Mỗi ô dưới là **trung bình [CI bootstrap 95% theo seed]** của độ phủ, gốc → chuẩn hóa. Mọi số và checkpoint nằm trong `e7_outside_s0_coverage.json`.

| Kịch bản | Mốc | 80% gốc → chuẩn hóa | 90% gốc → chuẩn hóa |
| --- | ---: | --- | --- |
| S1 | 10 | 0,7826 [0,7782; 0,7869] → 0,8085 [0,8027; 0,8136] | 0,8879 [0,8820; 0,8928] → 0,9054 [0,9009; 0,9101] |
| S1 | 15 | 0,7806 [0,7738; 0,7877] → 0,7953 [0,7863; 0,8038] | 0,8796 [0,8723; 0,8858] → 0,8973 [0,8891; 0,9048] |
| S1 | 20 | 0,7779 [0,7690; 0,7859] → 0,7894 [0,7829; 0,7949] | 0,8909 [0,8851; 0,8960] → 0,8979 [0,8923; 0,9038] |
| S1 | 25 | 0,7682 [0,7601; 0,7764] → 0,7816 [0,7721; 0,7916] | 0,8825 [0,8759; 0,8891] → 0,8854 [0,8786; 0,8917] |
| S2 | 10 | 0,7839 [0,7764; 0,7916] → 0,7993 [0,7915; 0,8074] | 0,8859 [0,8792; 0,8923] → 0,8974 [0,8895; 0,9056] |
| S2 | 15 | 0,7841 [0,7731; 0,7938] → 0,7986 [0,7890; 0,8088] | 0,8869 [0,8797; 0,8934] → 0,9001 [0,8912; 0,9085] |
| S2 | 20 | 0,7779 [0,7699; 0,7855] → 0,7956 [0,7878; 0,8039] | 0,8882 [0,8824; 0,8943] → 0,8960 [0,8873; 0,9045] |
| S2 | 25 | 0,7850 [0,7772; 0,7927] → 0,8012 [0,7934; 0,8099] | 0,8888 [0,8837; 0,8942] → 0,8999 [0,8934; 0,9064] |
| S3 | 10 | 0,7871 [0,7797; 0,7943] → 0,7977 [0,7884; 0,8073] | 0,8930 [0,8861; 0,8992] → 0,9001 [0,8948; 0,9053] |
| S3 | 15 | 0,7888 [0,7792; 0,7981] → 0,7985 [0,7896; 0,8066] | 0,8928 [0,8856; 0,9001] → 0,8979 [0,8909; 0,9039] |
| S3 | 20 | 0,7827 [0,7742; 0,7907] → 0,7945 [0,7859; 0,8034] | 0,8941 [0,8873; 0,9013] → 0,8988 [0,8933; 0,9045] |
| S3 | 25 | 0,7833 [0,7749; 0,7909] → 0,7981 [0,7908; 0,8054] | 0,8961 [0,8894; 0,9032] → 0,8996 [0,8933; 0,9056] |

Ở **thập phân vị dự báo cao nhất ngày 25**, độ phủ gốc → chuẩn hóa (trung bình [CI theo seed]):

| Kịch bản | Mức 80% | Mức 90% |
| --- | --- | --- |
| S1 | 0,3250 [0,3056; 0,3450] → 0,8069 [0,7881; 0,8275] | 0,5050 [0,4819; 0,5263] → 0,9081 [0,8906; 0,9250] |
| S2 | 0,4738 [0,4456; 0,5031] → 0,8006 [0,7738; 0,8269] | 0,6238 [0,5981; 0,6494] → 0,9063 [0,8850; 0,9269] |
| S3 | 0,4275 [0,3975; 0,4581] → 0,7781 [0,7469; 0,8125] | 0,6319 [0,6038; 0,6606] → 0,9012 [0,8800; 0,9219] |

Không mốc/mức nào của **khoảng active chuẩn hóa trên S2** có độ phủ trung bình thấp hơn danh nghĩa quá 0,05, nên điều kiện ghi `active.json.known_limitations` không kích hoạt. E7 **không đổi** mô hình, chính sách θ hay biến thể khoảng. Giới hạn: cần nhãn validation của từng kịch bản để hiệu chuẩn lại, không đo chuyển miền thiếu nhãn; cùng validation dùng fit thang và phân vị, nên không bảo đảm độ phủ hình thức. Dữ liệu mô phỏng **chỉ áp dụng cho các kịch bản đã tạo**.

## Kiểm toán I-03, I-07, I-08

- **I-03:** A0/A1/A2 đã đối chứng trên 20 seed S0; A1 làm WAPE ngày 20 và chi phí k=3 cao hơn A0 theo CI hộ và kiểm định dấu seed. A2 của XGB có WAPE trung bình thấp hơn theo CI hộ và CI seed nhưng **chưa vững theo kiểm định dấu** (14/20 seed, p=0,115318), đồng thời chi phí k=3 tăng. A2 vẫn dùng lịch sử gián tiếp qua avg3. Chưa có đối chứng dữ liệu thực.
- **I-07:** S1 cho lợi thế WAPE của RF/XGB so với LR có điều kiện; S0/S2/S3 không biện minh kết luận phi tuyến luôn tốt hơn. E5 chọn LR trên chi phí trung bình toàn lưới theo 005.
- **I-08:** E4 đầy đủ cho thấy chính sách xác suất của LR chưa đạt điều kiện 006 ở S3 σ=0,18, nên giữ θ. Điều này không xác nhận phát biểu cũ rằng học máy cảnh báo sớm hơn hai quy tắc đơn giản; cần đối chiếu trực tiếp thời gian dẫn và CI cặp trước khi đưa kết luận ấy.
