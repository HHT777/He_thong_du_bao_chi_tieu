# Thiết kế và kết quả E1–E7

**Chỉ áp dụng cho các kịch bản mô phỏng đã tạo.** Bảng đầy đủ theo `(scenario, sigma, model, mark_day)` ở `tables/model_metrics.csv`; mỗi hàng đọc trực tiếp `artifacts/results/e4_robustness.json:summary`. `mean ± SD` qua seed **không phải CI**. CI theo hộ và CI theo seed là hai đơn vị tái lấy mẫu khác nhau, được trình bày riêng.

| ID | Câu hỏi/biến thay đổi | Thiết kế thực tế | Kết quả có bằng chứng |
|---|---|---|---|
| E1 | Hạn mức/lịch sử có ích không? A0/A1/A2 | S0; một seed và 20 seed 200–219 | XGB A2 WAPE trung bình ngày 20 thấp hơn A0 nhưng thắng 14/20 seed, p dấu=0,115318: nhận định theo seed chưa vững; chi phí k=3 của A2 lại cao hơn A0 |
| E2 | Cơ chế S0–S3 ảnh hưởng thế nào? | Seed mặc định, CI cặp theo hộ | Ở S1, RF−LR WAPE ngày 20 ≈ −0,01774, CI [−0,02270;−0,01309]; XGB−LR ≈ −0,01461, CI [−0,01925;−0,00990] |
| E3 | Xác suất và khoảng gốc hoạt động ra sao? | LR conformal, logistic+Platt, HistGB+isotonic; validation hiệu chuẩn | Mốc 25 LR conformal 90% phủ chung 0,8700; nhóm dự báo cao nhất phủ 0,6875 trong một seed; Brier/ECE báo trong JSON |
| E4 | Kết quả bền qua seed, nhiễu, kịch bản? | **20 seed × 3 σ × 4 kịch bản = 240 ô COMPLETE**; mỗi ô có LR/RF/XGB, hai baseline, θ và xác suất | Mô hình cây lợi ở S1; không thống trị S0/S2/S3; chi phí trung bình toàn lưới LR thấp nhất |
| E5 | Active model/chính sách nào? | Quy tắc khóa trước ở 005/006, chỉ chọn khi 240 ô đủ | Chọn **LR**, giữ **θ**; chính sách xác suất không thỏa điều kiện S3 σ=0,18 |
| E6 | Khoảng LR chuẩn hóa giảm thiếu phủ nhóm cao? | S0, 20 seed, σ=0,12; cùng validation fit scale và phân vị | Độ phủ 90% nhóm dự báo cao ngày 25 **0,6425 → 0,9025**, tám độ phủ chung đạt tiêu chí đã khóa; chọn khoảng chuẩn hóa |
| E7 | Khoảng ngoài S0 ra sao? | S1–S3, 20 seed, σ=0,12; hiệu chuẩn trên validation kịch bản | Mốc 25, độ phủ 90% chung chuẩn hóa S1/S2/S3 **0,8854/0,8999/0,8996**; không thay mô hình/policy |

## Thước đo và cách diễn giải

| Chỉ số | Định nghĩa đúng mã | Chiều tốt hơn | Lưu ý |
|---|---|---|---|
| MAE | `mean(|ŷ−y|)` | Thấp | VND |
| WAPE | `sum(|ŷ−y|)/sum(y)` | Thấp | Tỷ lệ gộp; phải có tổng `y>0` |
| Chi phí cảnh báo | `(N_báo_sai+k×N_bỏ_sót)/N_kỳ` | Thấp | k=2/3/5 là trọng số quy ước, **không phải VND** |
| Báo đúng sớm | Có cảnh báo ở mốc **trước** `cross_day` | Nhiều | Cảnh báo đúng ngày đã vượt không được tính là sớm |
| Báo sai | Cảnh báo ở kỳ không vượt | Ít | `cross_day=0` |
| Bỏ sót | Kỳ vượt mà không có cảnh báo đúng sớm | Ít | Gồm cảnh báo muộn |
| Lead time | Trung bình `(cross_day−alert_day)` trên các kỳ đúng sớm | Lớn theo ngữ cảnh | Chỉ tính khi có hit; có thể NaN nếu không hit |
| Brier | Trung bình `(p−label)^2` | Thấp | Xác suất vượt; E3/E4 |
| ECE10 | Chênh lệch hiệu chuẩn theo 10 nhóm xác suất | Thấp | Phụ thuộc chia nhóm |
| Coverage | Tỷ lệ `y` nằm trong khoảng dự báo 80%/90% | Gần danh nghĩa | Không phải CI của trung bình |

**CI cặp** của hiệu RF−LR hoặc probability−θ dùng cùng hộ/seed trên hai phương án. Ở E4, bootstrap theo hộ tái lấy mẫu hộ trong mỗi seed; phân tích bổ sung 007 bootstrap **20 seed** B=2000 và kiểm định dấu hai phía chính xác. CI bootstrap, SD và p-value trả lời các câu hỏi khác nhau; số lần thắng không tự chứng minh ưu thế. Khoảng dự báo cho **một kỳ mới** khác CI của hiệu trung bình hay xác suất vượt. Với E6, cùng validation được dùng fit mô hình thang và hiệu chuẩn phân vị, rồi mô hình điểm active fit lại train+validation; không tuyên bố bảo đảm độ phủ split-conformal hình thức.

## Một lát cắt E4: σ=0,12, 20 seed

Mỗi ô là `WAPE ngày 20 / chi phí k=3` trung bình; độ lệch chuẩn và mọi mốc khác nằm trong CSV/JSON.

| Kịch bản | LR | RF | XGB |
|---|---|---|---|
| S0 | 0,051035 / 0,195375 | 0,051753 / 0,211375 | 0,051643 / 0,208000 |
| S1 | 0,081096 / 0,243000 | 0,063151 / 0,211313 | 0,064908 / 0,207375 |
| S2 | 0,051491 / 0,193562 | 0,052220 / 0,205250 | 0,052398 / 0,205875 |
| S3 | 0,071654 / 0,287625 | 0,072177 / 0,297438 | 0,072953 / 0,300000 |

S1 thay **vị trí chi trong tháng nhưng giữ tổng**; đây là cơ chế phù hợp với việc một quan hệ tuyến tính cố định theo lũy kế có thể kém thích nghi hơn cây. EDA-07 cho thấy đỉnh theo ngày, nhưng **không chứng minh độc nhất nguyên nhân** RF/XGB thắng. Ở S1 σ=0,12, CI bootstrap theo seed của hiệu WAPE ngày 20 RF−LR là [−0,018949;−0,016977], XGB−LR [−0,017007;−0,015385], 20/20 seed thắng LR, p dấu≈0,0000019; CI hộ của từng ô cũng dưới 0. Không ngoại suy ra dữ liệu thực.

Toàn lưới, chi phí k=3 trung bình là **0,226719 / 0,227042 / 0,229693** cho LR/RF/XGB. Quy tắc 005 lấy thấp nhất và cho phép ưu tiên mô hình đơn giản nếu trong một sai số chuẩn cặp; LR cũng đang thấp nhất. Quy tắc 006 mặc định θ; xác suất cần CI tốt hơn ở S0/S1 và không tệ hơn ở S2/S3 cho mọi σ. S3 σ=0,18 có CI xác suất−θ **[−0,00750;0,002125]**, nên không thỏa; không đổi θ. Tập test E4 đã tham gia lựa chọn active, nên cần một tập độc lập khác để xác nhận cuối cùng.

Chi tiết E1–E7, provenance SHA và CI ở `artifacts/results/` và `docs/generated/rq_summary.md`. Không thay số vàng `legacy_reference`; hồi quy môi trường dùng `env_baseline` của `reproduction.json`.
