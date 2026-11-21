# P2 — Nâng tầm nghiên cứu: đối chứng, kịch bản khó, xác suất vượt, hiệu chuẩn

**Mục tiêu:** trả lời nghiêm túc các điểm yếu khoa học hiện có. (a) Báo cáo tự thừa nhận chưa loại được "rò rỉ qua hạn mức". (b) Học máy phi tuyến không thắng hồi quy tuyến tính — có thể vì bộ sinh gần như tuyến tính; cần kịch bản khó hơn để biết khi nào học máy mới có ích. (c) Cảnh báo cần **xác suất vượt** và **khoảng dự báo**, không chỉ điểm dự báo. Tiền đề: P1 PASS.

## Đọc trước
`AGENTS.md`, `docs/audit/INCONSISTENCIES.md` (I-03, I-07, I-08), `src/ngansach/*`.

## Việc cần làm
### E1. Đối chứng loại hạn mức (ablation) — `experiments/e1_ablation.py`
Thêm `normalize_by="avg3"` (đặc trưng và mục tiêu chia cho chi trung bình 3 tháng trước thay vì hạn mức; `legacy/thuc_nghiem.py` có hàm `feats2` làm tham khảo ý tưởng). Ba cấu hình: **A0** hiện tại; **A1** không dùng hạn mức (chia avg3); **A2** A1 và bỏ các đặc trưng lịch sử (chỉ dữ liệu trong tháng). So WAPE, MAE, chi phí RQ2 với bootstrap theo hộ.

### E2. Kịch bản khó — `src/ngansach/sim/scenarios.py`
Bốn kịch bản **S0–S3**. **S0 = bộ sinh hiện tại, phải trùng khít** (mọi ngẫu nhiên thêm dùng một `default_rng(seed + 10_000)` riêng để không đổi dòng RNG của S0).
- S1 *lương/hóa đơn theo ngày*: mỗi hộ có ngày trả cố định p∈{1,5,10,15,25}; một khoản dồn 15–30% tổng tháng rơi vào ngày p (giữ nguyên tổng tháng).
- S2 *đổi chế độ chi tiêu*: từ tháng 18, 30% hộ ngẫu nhiên đổi mức chi nền ×U(0,85;1,15) nhưng hạn mức vẫn tính theo kỳ vọng cũ (concept drift ở tập kiểm tra).
- S3 *khoản lớn đột xuất*: xác suất 15%/tháng có một khoản lớn bằng 20–60% tổng tháng ở ngày ngẫu nhiên.
Đây là **giả định bổ sung do đề tài đặt ra**, ghi rõ trong mọi bảng/biểu đồ, không phải thực tế.

### E3. Xác suất vượt & khoảng dự báo — `src/ngansach/models/probabilistic.py`
Ba phương pháp, cùng đặc trưng, cùng chia tập (hiệu chuẩn chỉ dùng tập **kiểm định**):
1. **Conformal-LR**: hồi quy tuyến tính + phân vị sai số dư (split conformal) theo từng mốc ⇒ khoảng 80%/90% và `P(tổng chi > hạn mức)` từ CDF thực nghiệm của phần dư.
2. **Logistic**: hồi quy logistic dự đoán trực tiếp `vượt` + hiệu chuẩn Platt/isotonic.
3. **HistGB-cal**: `HistGradientBoostingClassifier` + hiệu chuẩn isotonic.
Chỉ số: Brier, log-loss, ROC-AUC, **ECE (10 bin)**, đường hiệu chuẩn (reliability), độ phủ thực nghiệm của khoảng 80%/90% (so với danh nghĩa), theo từng mốc.
**Chính sách cảnh báo theo xác suất:** cảnh báo ở mốc đầu tiên có `P ≥ p*`. So hai cách chọn p*: (i) p* = 1/(1+k) (ngưỡng Bayes cho chi phí báo sai=1, bỏ sót=k — chỉ là xấp xỉ vì bỏ qua yếu tố thời điểm), (ii) p* chọn trên tập kiểm định. So với chính sách θ×hạn mức cũ.

### E4. Độ vững — `experiments/e4_robustness.py`
20 seed (200–219) × σ∈{0,08; 0,12; 0,18} × S0–S3. Báo cáo: trung bình ± độ lệch chuẩn, **số lần thắng**, hiệu cặp (paired) so với LR, bootstrap theo hộ cho hiệu WAPE/chi phí. Có cờ `--quick` (3 seed, S0–S1) cho CI.

### E5. Chọn mô hình dùng trong sản phẩm — `experiments/select_active.py`
Quy tắc cố định, ghi trong `docs/decisions/`: chọn mô hình có chi phí k=3 trung bình thấp nhất qua S0–S3; nếu chênh < 1 sai số chuẩn thì chọn mô hình **đơn giản hơn** (LR > RF > XGB). Huấn luyện lại trên train+val của S0, lưu `artifacts/models/active.joblib` + `active.json` (tên, phiên bản thư viện, seed, đặc trưng, bảng phân vị conformal theo mốc, θ/p* khuyến nghị, ngày huấn luyện, git SHA). Cung cấp `ngansach.forecast_service.predict(features_dict, mark_day) -> {point, lo80, hi80, lo90, hi90, p_exceed, method, confidence, contributions}`; với LR, `contributions` = hệ số × giá trị từng đặc trưng (để giải thích cảnh báo, BR12).

### Đầu ra
`artifacts/results/{e1_ablation,e2_scenarios,e3_probabilistic,e4_robustness,select_active}.json` + hình PNG ở `artifacts/figures/` (nhãn tiếng Việt, ghi kịch bản, seed). Mỗi JSON có `schema_version`, `config`, `seed(s)`, `library_versions`, `git_sha`, `disclaimer`. `make exp-quick`, `make exp-all` chạy được.

## Tiêu chí hoàn thành
- [ ] S0 trùng khít dữ liệu P1 (test).
- [ ] Mỗi kết luận đi kèm khoảng tin cậy; không câu nào "tốt hơn" khi khoảng chứa 0.
- [ ] Độ phủ khoảng 80%/90% và ECE được báo cáo cho cả mô hình tốt lẫn xấu.
- [ ] `docs/generated/rq_summary.md` (tiếng Việt) tóm tắt **đúng như số liệu**, nêu rõ cả kết quả bất lợi cho học máy nếu có; liệt kê điều đã giải quyết/chưa giải quyết cho I-03, I-07, I-08.
- [ ] `predict()` có test không rò rỉ và test hợp đồng đầu ra.

## Không được làm
Không chọn lọc seed/kịch bản. Không thay định nghĩa "bắt đúng/báo sai/bỏ sót". Không dùng tập kiểm tra để hiệu chuẩn hay chọn ngưỡng.
