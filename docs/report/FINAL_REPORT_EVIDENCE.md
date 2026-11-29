# Truy vết bản báo cáo cuối

Tài liệu này dành cho rà soát kỹ thuật; các đường dẫn bên dưới không xuất hiện trong thân báo cáo Word. Bản Word được dựng bằng `scripts/build_report_docx.py --draft --final-layout` từ `docs/report/final_sections/` và các hình nguồn trong `docs/report/final_diagrams/`.

| Nhận định trong Word | Nguồn kiểm chứng |
|---|---|
| Hai quy trình AS-IS là giả thuyết, TO-BE là đề xuất | `docs/report/final_sections/chuong_1.md`, `chuong_2.md`; `docs/report/final_diagrams/01_asis_ke_hoach.puml` đến `04_tobe_kiem_soat.puml`; quy tắc và use case `docs/rules/BR.md`, `docs/rules/UC.md` |
| Phiên bản hạn mức, giao dịch, dự báo, cảnh báo và quyết định được lưu/truy vết | `app/db/models.py`, `app/domain/`, `app/services/`; `docs/report/generated/data_dictionary.md`; `docs/report/generated/erd.puml` |
| Chỉ dùng giao dịch quan sát được tại mốc dự báo | `app/domain/forecasting.py`, `src/ngansach/`; test `tests/test_p4_stage_a_domain.py` và các test rò rỉ P1/P3 |
| 240 ô E4, WAPE và chi phí theo S0–S3 | `artifacts/results/e4_robustness.json`; `docs/generated/rq_summary.md`; hình `docs/generated/e4_wape_day20_sigma012.png` |
| Hiệu RF/XGBoost−LR và CI theo seed tại S1; XGBoost A2 thắng 14/20 seed, p=0,115 | `artifacts/results/p2c_seed_analysis.json`, `artifacts/results/e1_multiseed.json`; `docs/generated/rq_summary.md` |
| Chọn LR theo chi phí toàn lưới, giữ chính sách θ | `artifacts/results/select_active.json`, `artifacts/models/active.json`; quyết định 005 và 006 trong `docs/decisions/` |
| Độ phủ mốc 25 tăng từ 0,6425 lên 0,9025 ở nhóm dự báo cao nhất | `artifacts/results/e6_normalized_conformal.json`; đối chiếu ngoài S0 tại `artifacts/results/e7_outside_s0_coverage.json` |
| WAPE và chi phí Berka ở margin 0,05; CI cặp theo tài khoản | `artifacts/results/external_berka.json`; `docs/generated/external_validation.md`; `docs/data_card_berka.md` |
| 134 test nhanh Pass, 29 slow/e2e bị loại khỏi nhóm nhanh | `docs/generated/pytest_quick.xml`, `docs/generated/test_summary.json`; lệnh `scripts/tasks.py check` |
| Sơ đồ và hình giao diện | `docs/report/final_diagrams/*.puml`, `docs/report/diagrams/*.puml`, `docs/report/final_figures/`, `docs/report/figures/`, `docs/screenshots/stage_c_*.png` |
| Tài liệu tham khảo trong Word | Tám mục `verified: true` tại `docs/report/references.yaml`; các nguồn chưa xác minh không đưa vào Word |

Các con số và hình trong Word cần được dựng lại từ nguồn nêu trên khi thay đổi JSON hoặc mã nghiên cứu. Không dùng bản PDF báo cáo cũ làm nguồn số liệu mới.
