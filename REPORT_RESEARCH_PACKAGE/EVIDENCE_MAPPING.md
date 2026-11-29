# Ánh xạ bằng chứng nghiên cứu

Các đường dẫn ở đây tính từ gốc repository; khóa JSON đủ để tìm lại số. `EDA_AUDIT.json` là bản sao của `artifacts/results/research_audit_eda.json` do lượt này tạo. Không sửa JSON E1–E7 hay `legacy/`.

| Nhận định/số | Giá trị | Nguồn chính | Hàm/khóa | Trạng thái |
|---|---|---|---|---|
| Cấu hình sinh mặc định | seed 20261116; 200 hộ; 24 tháng; σ=0,12 | `src/ngansach/config.py` | `SimConfig` | Đọc mã, EDA tái chạy |
| Cơ chế S0–S3 | S1 dồn ngày, S2 dịch mức từ tháng 18, S3 cú sốc | `src/ngansach/sim/scenarios.py` | `ASSUMPTIONS`, `generate_scenario` | Đọc mã |
| Kỳ và hàng mốc một seed | 4.200; 16.800 | `artifacts/results/research_audit_eda.json` | `overview[0]` | Tính bổ sung từ generator |
| Số tập S0 | train 10.400; val/test mỗi 3.200 hàng | `artifacts/results/research_audit_eda.json` | `split` | Tính bổ sung, đối chiếu `splits.py` |
| S0 train: kỳ vượt | 948/2.600 | `artifacts/results/research_audit_eda.json` | `quality[0]` | EDA bổ sung, không dùng chọn model |
| Chi ngày dương S0 train | trung vị 300.000 VND | `artifacts/results/research_audit_eda.json` | `descriptive_statistics` | EDA bổ sung |
| Bảy đặc trưng A0/active | tên/công thức | `src/ngansach/features.py`, `app/domain/forecasting.py` | `FEATURES`, `build_mark_table`, `checkpoint_features` | Đọc mã; mẫu CSV đối chiếu |
| Chia tháng mô phỏng | 3–15 / 16–19 / 20–23 | `src/ngansach/splits.py` | `temporal_split` | Đọc mã |
| Cấu hình LR/RF/XGB | 300 cây RF; 500 vòng XGB; LR tuyến tính | `src/ngansach/models/registry.py` | `make_models` | Đọc mã |
| Chi phí cảnh báo | `(false_alarm+k×missed)/periods` | `src/ngansach/evaluation/alerts.py` | `evaluate_alerts` | Đọc mã |
| E4 đủ lưới | 240/240 | `artifacts/results/e4_robustness.json` | `status`, `completed_cells`, `expected_cells` | JSON thực nghiệm đã khóa |
| E1 XGB A2 | 14/20 seed thắng, p dấu 0,115318 | `artifacts/results/e1_multiseed.json`, `p2c_seed_analysis.json` | `summary`, phân tích mức seed | JSON đã khóa |
| Chi phí E5 | LR 0,226719; RF 0,227042; XGB 0,229693 | `artifacts/results/select_active.json` | `choice.mean_cost3` | JSON đã khóa |
| Chính sách θ | `recommended=theta` | `artifacts/results/select_active.json` | `alert_policy` | Quyết định 006 và JSON |
| E6 nhóm cao ngày 25, 90% | 0,6425 → 0,9025 | `artifacts/results/e6_normalized_conformal.json` | `summary.25.90` | JSON đã khóa |
| E7 mốc 25 ngoài S0 | S1/S2/S3 90% chuẩn hóa 0,8854/0,8999/0,8996 | `artifacts/results/e7_outside_s0_coverage.json` | `summary.*.25.90.normalized.mean` | JSON đã khóa |
| Berka nguồn | 1.056.320 dòng; 4.500 tài khoản | `artifacts/results/berka_source_inspection.json` | `row_count`, `account_count` | Đối chiếu dữ liệu thật; không đóng gói raw |
| Berka train/val/test | 1993–96 / 1997 / 1998; sàn 3.263,2 | `docs/decisions/011-p3-berka-years.md`, `berka_source_inspection.json` | `calendar_split`, `training_floor` | Khóa trước T1/T2 |
| Berka T1 margin 0,05 | WAPE20 LR 0,308230; RF 0,275977; XGB 0,277554 | `artifacts/results/external_berka.json` | `margins.0.05.T1.wape.*.20` | JSON đã khóa |
| Berka T1 chi phí k=3 | LR 0,907771; RF 0,760410; XGB 0,742033 | `artifacts/results/external_berka.json` | `margins.0.05.T1.alerts.3.*.cost` | JSON đã khóa |
| Suy luận ứng dụng | LR offline, tính feature as-of online | `app/domain/forecasting.py`, `src/ngansach/forecast_service.py` | `checkpoint_features`, `forecast_at`, `predict` | Đọc mã/test BR06 |

`tables/model_metrics.csv`, `model_metrics_by_seed.csv`, `alert_policy_by_seed.csv` và `berka_results.csv` là phép trích xuất JSON có cột nguồn; `tables/data_quality.csv`, `descriptive_statistics.csv`, `dataset_overview.csv` là EDA bổ sung, nguồn `EDA_AUDIT.json`. `figures/diagram_*.png` là sơ đồ giải thích từ mã, không phải bằng chứng độc lập của kết quả.
