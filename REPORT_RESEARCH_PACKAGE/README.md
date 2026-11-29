# Gói kiểm toán nghiên cứu Machine Learning

Nguồn tài liệu chính: `RESEARCH_SUMMARY.md`; tài liệu chi tiết gồm `DATA_GENERATION.md`, `EDA_REPORT.md`, `FEATURE_ENGINEERING.md`, `MODEL_TRAINING.md`, `EXPERIMENT_RESULTS.md`, `BERKA_ANALYSIS.md`, `SYSTEM_INTEGRATION.md`. Truy vết ở `EVIDENCE_MAPPING.md`; các khoảng trống ở `MISSING_INFORMATION.md`; nội dung chọn cho Word ở `REPORT_CONTENT_RECOMMENDATION.md`.

`tables/` có 12 CSV UTF-8 có BOM: 10 bảng tổng hợp và hai bảng theo từng seed cho WAPE/chi phí/chính sách; `samples/` chỉ chứa dữ liệu **mô phỏng** nhỏ, `figures/` có EDA và sơ đồ PNG 300 DPI. `EDA_AUDIT.json` là bản sao của artifact EDA bổ sung; `build_research_package.py` là bản sao mã dựng để kiểm tra. Không có dữ liệu Berka thô, DB, khóa bí mật hay file legacy trong ZIP.

Từ gốc repo, tái tạo bảng/EDA/hình bằng:

```powershell
.\.venv\Scripts\python.exe scripts/build_research_package.py
```

Lệnh trên chỉ đọc mã và artifact cũ; tạo riêng `artifacts/results/research_audit_eda.json` và gói này. EDA dùng seed `20261116`, σ=0,12, tháng huấn luyện 3–15; biểu đồ EDA-12 so sánh ba tập chỉ để mô tả hậu nghiệm. Không chạy lại E1–E7, không huấn luyện hay thay active model. JSON E1–E7 là nguồn số nghiên cứu đã khóa.
