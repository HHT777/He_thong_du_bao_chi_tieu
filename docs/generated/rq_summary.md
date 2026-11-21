# Tóm tắt nghiên cứu P2

Nguồn số: [`e1_ablation.json`](../../artifacts/results/e1_ablation.json), [`e2_scenarios.json`](../../artifacts/results/e2_scenarios.json), [`e3_probabilistic.json`](../../artifacts/results/e3_probabilistic.json), [`e4_robustness.json`](../../artifacts/results/e4_robustness.json), [`select_active.json`](../../artifacts/results/select_active.json). Tất cả là dữ liệu mô phỏng: **chỉ áp dụng cho các kịch bản đã tạo**. S1–S3 là giả định bổ sung do đề tài đặt ra, không phải dữ liệu thực tế.

## E1 — Loại hạn mức khỏi mô hình

A0 dùng chuẩn hóa theo hạn mức; A1 dùng trung bình chi của ba tháng trước; A2 như A1 nhưng bỏ các đặc trưng lịch sử tường minh. A2 vẫn cần trung bình ba tháng làm mẫu số, nên chưa phải mô hình chỉ dùng dữ liệu trong tháng theo nghĩa tuyệt đối. A0 khớp `env_baseline` của [`reproduction.json`](../../artifacts/results/reproduction.json): WAPE trong ±1e-6 và chi phí k=3 bằng đúng. `legacy_reference` chỉ là đối chiếu lịch sử.

Ở ngày 20, hiệu WAPE của LR A1−A0 là −0,000964 (CI bootstrap theo hộ 95%: [−0,002234; 0,000224]); bằng chứng chưa đủ để nói A1 cải thiện. LR A2−A0 là −0,001947 (CI [−0,003148; −0,000709]); XGB A2−A0 là −0,002700 (CI [−0,004714; −0,000434]); RF A2−A0 là 0,000116 (CI [−0,002129; 0,002405]). Các hiệu này chỉ phản ánh một seed S0. Bảng đầy đủ WAPE, MAE, chi phí và các CI ở JSON E1.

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

Độ phủ ngày 20 có CI bootstrap theo hộ: mức 80% [0,7513; 0,8200], mức 90% [0,8506; 0,9050]. JSON E3 ghi CI cho Brier, log-loss, ROC-AUC, ECE, độ phủ ở cả bốn mốc và dữ liệu đường hiệu chuẩn. Ở k=3, ngưỡng Bayes xấp xỉ p*=0,25 cho Conformal-LR có chi phí 0,26875; ngưỡng chọn trên validation p*=0,41 có chi phí 0,19875; θ của LR điểm có chi phí 0,215. Đây là số đo test, chưa có CI cặp cho hiệu chi phí giữa chính sách nên chưa khẳng định chính sách xác suất tốt hơn.

## E4 — Độ vững quick và E5

Lưới quick hoàn tất 18 ô: seed 200–202 × σ 0,08/0,12/0,18 × S0/S1. Lưới đầy đủ giữ nguyên 240 ô, **chưa chạy trong sandbox**. Ở S1, RF và XGB có WAPE ngày 20 thấp hơn LR trong 9/9 ô mỗi mô hình; 9/9 CI bootstrap theo hộ mỗi mô hình nằm dưới 0. Ở S0, không ô nào có CI chứng minh RF hoặc XGB tốt hơn LR. Chi phí k=3 thay đổi theo σ và mô hình; chưa có kết luận nhất quán. JSON E4 chứa trung bình, độ lệch chuẩn, số lần thắng và từng CI theo ô. Đây chỉ là thăm dò quick, chưa thay thế lưới đầy đủ.

E5 có trạng thái `WAITING_FULL_E4` trong JSON. Chưa tạo `active.joblib`/`active.json`, chưa chọn mô hình sản phẩm. Quy tắc chọn đã cố định ở [`005-p2-active-model-selection.md`](../decisions/005-p2-active-model-selection.md).

## Kiểm toán I-03, I-07, I-08

- **I-03:** đã có đối chứng bỏ hạn mức khỏi đặc trưng và mục tiêu (A1/A2); A2 còn dùng lịch sử gián tiếp qua mẫu số avg3. Chưa có đối chứng dữ liệu thực.
- **I-07:** kết luận cũ rằng phi tuyến nói chung có lợi thế không được giữ. S0 không cho thấy RF tốt hơn LR, XGB kém hơn LR ở ngày 20; S1 cho thấy lợi thế WAPE có điều kiện, không chứng minh chi phí tốt hơn.
- **I-08:** đã so chính sách xác suất với θ và ghi số ngày dẫn, báo sai, bỏ sót trong JSON E3. Chưa có bằng chứng thống kê rằng học máy cảnh báo sớm hơn quy tắc đơn giản; phát biểu cũ chưa được xác nhận.
