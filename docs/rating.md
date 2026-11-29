# Đánh giá hiện trạng hệ thống và nghiên cứu

**Ngày rà soát:** 29/11/2026. Đây là checklist nội bộ để chọn nội dung đưa vào báo cáo, **không phải điểm chấm của giảng viên**. “Đã làm” nghĩa là có mã hoặc artifact; “đã kiểm chứng” chỉ dùng khi có kết quả kiểm tra tương ứng. Các kết quả trên dữ liệu mô phỏng **chỉ áp dụng cho các kịch bản đã tạo**.

## Nhận định ngắn

Đề tài đã có **nguyên mẫu web chạy cục bộ** nối quản lý kỳ ngân sách, giao dịch, hạn mức, dự báo, cảnh báo, quyết định và đối chiếu; có kiểm thử nhanh cho API/quy tắc. Phần nghiên cứu đã hoàn thành lưới E4 và chọn **LR + chính sách θ** theo quyết định 005/006. Chưa có bằng chứng triển khai production, thử nghiệm với người dùng thật hoặc xác nhận độc lập rằng hệ thống làm giảm chi vượt ngân sách.

## Checklist sản phẩm và nghiệp vụ

| Mục | Trạng thái | Có thể viết trong báo cáo | Bằng chứng / giới hạn |
|---|---|---|---|
| Quy tắc nghiệp vụ BR01–BR19, use case UC01–UC10 | [x] Đã đặc tả và truy vết | Phạm vi nghiệp vụ có 19 BR và 10 UC | [BR](rules/BR.md), [UC](rules/UC.md), [truy vết](traceability.md); lệnh `check` xác nhận mã/test tương ứng |
| Tài khoản, đăng ký/đăng nhập, cô lập người dùng | [x] Đã hiện thực và có test API | Người dùng chỉ thấy dữ liệu thuộc mình; truy cập chéo trả 404 | [router](../app/routers/auth.py), [test API](../tests/test_p4_stage_b_quality.py) |
| Kỳ ngân sách, nhóm chi, hạn mức theo phiên bản | [x] Đã hiện thực và có test | Có thể tạo kỳ, nhóm chi và lưu lịch sử điều chỉnh hạn mức | [router kỳ](../app/routers/periods.py), [router hạn mức](../app/routers/limits.py), [test DB](../tests/test_p4_stage_a_db.py) |
| Ghi/sửa/xóa giao dịch, nghi trùng, rà soát | [x] Đã hiện thực và có test | Có xác nhận nghi trùng; thay đổi giao dịch tạo revision; giao dịch lớn được rà soát | [router giao dịch](../app/routers/transactions.py), [test domain](../tests/test_p4_stage_a_domain.py) |
| Chống rò rỉ ở mốc dự báo (BR06) | [x] Đã hiện thực và có test | Dự báo tại ngày `d` chỉ dùng giao dịch có ngày giao dịch **và ngày nhập** không sau `d` | [domain dự báo](../app/domain/forecasting.py), [test BR06](../tests/test_p4_stage_a_domain.py) |
| Dự báo ở mốc 10/15/20/25 và cảnh báo theo θ | [x] Đã hiện thực và có test | Có dự báo điểm, khoảng dự báo, giải thích và so ngưỡng hạn mức để phát cảnh báo | [router dự báo](../app/routers/forecasts.py), [mô hình đã chọn](../artifacts/models/active.json), [quyết định 005](decisions/005-p2-active-model-selection.md) |
| Xác nhận/hoãn/bác bỏ cảnh báo, đóng kỳ, đối chiếu, truy vết | [x] Đã hiện thực và có test API | Quyết định được lưu; bác bỏ cần lý do; sau đóng kỳ có đối chiếu và audit | [router cảnh báo](../app/routers/alerts.py), [đóng kỳ](../app/routers/close.py), [audit](../app/routers/audit.py), [test API](../tests/test_p4_stage_b_api.py) |
| Bảo vệ ba bảng chỉ thêm dòng | [x] Đã hiện thực và có test SQLite | `budget_limit`, `transaction_revision`, `decision` không cho UPDATE/DELETE qua trigger | [migration](../migrations/versions/50d9f24d5d63_initial_budget_schema.py), [test DB](../tests/test_p4_stage_a_db.py) |
| Dashboard, giao dịch, hạn mức, cảnh báo, đối chiếu, Lab và demo | [x] Có mã giao diện và E2E cục bộ | Các màn hình chính và dữ liệu demo đã được xây dựng; luồng trình duyệt đã qua kiểm thử tự động trên máy này | [mã giao diện](../web/js/views/), [JUnit E2E](generated/pytest_e2e.xml); chưa thay thế kiểm thử người dùng hoặc nhiều trình duyệt |
| Dữ liệu demo và luồng API thực chạy | [x] Có script và test | Có luồng minh họa riêng khi `DEMO_MODE=true` | [demo_flow.py](../scripts/demo_flow.py), [demo service](../app/services/demo_service.py); kết quả thực chạy gần nhất cần kiểm tra lại trước khi nộp |

## Checklist dữ liệu và Machine Learning

| Mục | Trạng thái | Có thể viết trong báo cáo | Bằng chứng / giới hạn |
|---|---|---|---|
| Bộ sinh mô phỏng và bốn kịch bản S0–S3 | [x] Đã hiện thực, tái lập theo seed | Sinh dữ liệu hộ-tháng 30 ngày, có mùa vụ/nhiễu và ba giả định bổ sung | [mã sinh](../src/ngansach/sim/generator.py), [kịch bản](../src/ngansach/sim/scenarios.py), [mô tả có công thức](../REPORT_RESEARCH_PACKAGE/DATA_GENERATION.md). **Ô chi ngày không phải giao dịch riêng lẻ** |
| Tiền xử lý, bảy đặc trưng và chia train/validation/test theo thời gian | [x] Đã hiện thực và có kiểm tra | Mốc chỉ dùng lũy kế đến ngày quan sát; train 3–15, validation 16–19, test 20–23 | [features.py](../src/ngansach/features.py), [splits.py](../src/ngansach/splits.py), [từ điển đặc trưng](../REPORT_RESEARCH_PACKAGE/FEATURE_ENGINEERING.md) |
| LR, RF, XGBoost và hai quy tắc đơn giản | [x] Đã huấn luyện/đánh giá | So sánh mô hình hồi quy với ngoại suy tuyến tính và tỷ lệ lũy kế điển hình | [registry.py](../src/ngansach/models/registry.py), [baselines.py](../src/ngansach/models/baselines.py), [cấu hình](../REPORT_RESEARCH_PACKAGE/MODEL_TRAINING.md); **không có Grid Search** |
| E1–E7 và lưới E4 | [x] Có artifact hoàn chỉnh | E4 gồm **240/240 ô** (20 seed × 3 σ × 4 kịch bản) và phân tích CI | [E4 JSON](../artifacts/results/e4_robustness.json), [kết quả](../REPORT_RESEARCH_PACKAGE/EXPERIMENT_RESULTS.md) |
| Chọn active model và chính sách cảnh báo | [x] Đã khóa và tích hợp | **LR + θ**; chi phí k=3 toàn lưới LR 0,226719, RF 0,227042, XGB 0,229693 | [JSON chọn mô hình](../artifacts/results/select_active.json), quyết định [005](decisions/005-p2-active-model-selection.md)/[006](decisions/006-alert-policy-selection.md); chênh lệch nhỏ, **không nói LR thắng mọi kịch bản** |
| Khoảng dự báo và xác suất vượt | [x] Có đánh giá thực nghiệm | E6 chọn khoảng conformal chuẩn hóa; xác suất là thông tin hỗ trợ, **không phải chính sách cảnh báo active** | [E6](../artifacts/results/e6_normalized_conformal.json), [E7](../artifacts/results/e7_outside_s0_coverage.json); không khẳng định bảo đảm độ phủ hình thức |
| Berka: kiểm tra ngoài mô phỏng | [x] Có T1/T2 và bốn margin | T1 RF/XGB tốt hơn LR trên **dòng tiền ra tài khoản ngân hàng** theo CI cặp tại margin đã xét; active LR giữ nguyên | [kết quả Berka](../artifacts/results/external_berka.json), [data card](data_card_berka.md), [quyết định 012](decisions/012-p3-real-data-finding.md). Berka **không phải chi tiêu hộ gia đình có phân loại** |
| EDA tổng hợp để giải thích dữ liệu | [x] Mới bổ sung hậu nghiệm | Có thống kê train, kiểm tra chất lượng và hình mô tả, dùng để giải thích **sau** nghiên cứu | [EDA_REPORT](../REPORT_RESEARCH_PACKAGE/EDA_REPORT.md), [JSON EDA](../artifacts/results/research_audit_eda.json); không trình bày như EDA đã làm trước khi chọn mô hình |

## Checklist kiểm thử, vận hành và việc chưa làm

| Mục | Trạng thái hiện tại | Cách viết trung thực trong báo cáo / việc cần tiếp |
|---|---|---|
| Kiểm thử nhanh, lint, truy vết, checksum legacy | [x] **Đã chạy trong lượt rà soát** | `.\.venv\Scripts\python.exe scripts/tasks.py check`: **134 passed, 29 deselected**, lint đạt; kiểm tra 19 BR, 10 UC và 12 file legacy. “Deselected” **không phải Pass** |
| Ma trận test case theo UC | [x] Có báo cáo từ JUnit XML | [test_summary.json](generated/test_summary.json): **25 Pass, 0 Fail, 0 Chưa chạy**; đây là thống kê test case ánh xạ UC, khác tổng 134 pytest nhanh và 24 pytest E2E |
| E2E Chromium của phiên bản hiện tại | [x] Đã chạy ngoài sandbox | Thăm dò Chromium headless đạt; `pytest -m e2e -q` **24 Pass**, sau đó `build_test_report.py --require-e2e` **24 Pass**, tạo [JUnit XML](generated/pytest_e2e.xml). Trong sandbox vẫn bị `WinError 5` khi mở tiến trình Node; đây là giới hạn sandbox, **không phải lỗi frontend**. Chưa kiểm tra Firefox/WebKit hoặc CI runner |
| Docker build/chạy thật và CI trên runner | [ ] Chưa xác nhận | Docker/Compose có cấu hình, nhưng Docker daemon không kết nối được trong môi trường kiểm tra; GitHub Actions chưa xác nhận chạy trên runner. Xem [security.md](security.md) |
| Kiểm toán phụ thuộc trực tuyến | [ ] Chưa chạy | `pip-audit` chưa chạy do môi trường không cài qua mạng; không khẳng định phụ thuộc đã sạch lỗ hổng |
| Thử nghiệm với người dùng/ngân sách hộ gia đình thật | [ ] Chưa thực hiện | Chưa đo giảm thời gian thao tác, giảm chi vượt, mức hiểu cảnh báo hoặc tác động hành vi; Berka không thay thế phép thử này |
| Xác nhận độc lập active LR | [ ] Chưa có | Lưới E4 đã tham gia quy tắc chọn active; điểm trên chính lưới đó không phải kiểm chứng độc lập của lựa chọn cuối |
| Huấn luyện lại tự động trong sản phẩm | [ ] Chưa hiện thực | Ứng dụng suy luận bằng mô hình lưu sẵn; không tuyên bố học online hay tự cập nhật sau giao dịch mới |
| Triển khai nhiều tiến trình an toàn đầy đủ | [ ] Chưa xác nhận | Bộ đếm giới hạn đăng nhập nằm trong bộ nhớ từng tiến trình; cần cơ chế dùng chung nếu triển khai nhiều worker |

**Kết luận dùng cho báo cáo:** có thể trình bày đây là **nguyên mẫu hệ thống thông tin và nghiên cứu thực nghiệm có thể truy vết**, với chức năng cốt lõi, kiểm thử nhanh và **Chromium E2E cục bộ** đã chạy đạt. Các lợi ích kinh tế/hành vi, Docker production, khả năng chạy trên nhiều trình duyệt/CI và khả năng khái quát sang chi tiêu hộ gia đình **chưa được chứng minh**. Những giới hạn đó cần nằm cạnh kết quả, không đặt ở một câu chú thích nhỏ cuối báo cáo.
