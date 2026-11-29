# Tổng hợp E4 tại σ = 0,12

Nguồn: `artifacts/results/e4_robustness.json`; trung bình ± độ lệch chuẩn qua seed, không phải khoảng tin cậy.

| Kịch bản | WAPE ngày 20 — LR | WAPE ngày 20 — RF | WAPE ngày 20 — XGB | Chi phí k=3 — LR | Chi phí k=3 — RF | Chi phí k=3 — XGB |
|---|---:|---:|---:|---:|---:|---:|
| S0 | 5.10% ± 0.19% | 5.18% ± 0.19% | 5.16% ± 0.20% | 0.195 ± 0.023 | 0.211 ± 0.025 | 0.208 ± 0.023 |
| S1 | 8.11% ± 0.42% | 6.32% ± 0.31% | 6.49% ± 0.34% | 0.243 ± 0.029 | 0.211 ± 0.023 | 0.207 ± 0.025 |
| S2 | 5.15% ± 0.20% | 5.22% ± 0.22% | 5.24% ± 0.21% | 0.194 ± 0.024 | 0.205 ± 0.025 | 0.206 ± 0.023 |
| S3 | 7.17% ± 0.38% | 7.22% ± 0.37% | 7.30% ± 0.37% | 0.288 ± 0.022 | 0.297 ± 0.027 | 0.300 ± 0.031 |

Các số được đọc từ `summary` cho σ=0,12; không gộp độ lệch chuẩn giữa các mức σ. Chi phí là hàm tổn thất của thực nghiệm, không phải chi phí tiền tệ thực tế.
