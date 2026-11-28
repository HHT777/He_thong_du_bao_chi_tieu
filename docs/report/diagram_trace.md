# Truy vết sơ đồ

Mỗi mục trong cột “Phần tử” được đối chiếu với nguồn mã hoặc đặc tả trong cột “Nguồn”.

| Sơ đồ | Phần tử | Nguồn |
|---|---|---|
| 01_usecase | Tác nhân Chủ ngân sách; UC01–UC10 | `docs/rules/UC.md:UC01–UC10` |
| 01_usecase | Điều chỉnh hạn mức từ UC07 sang UC01 | `docs/rules/UC.md:UC07` |
| 01_usecase | Chú thích điều khiển demo | `app/routers/demo.py:seed` (chỉ DEMO_MODE) |
| 02_activity_nhap_giao_dich | Nhập và kiểm tra dữ liệu giao dịch | `app/routers/transactions.py:create`; `app/services/tx_service.py:create_transaction`; `app/domain/rules.py:validate_transaction`; BR05 |
| 02_activity_nhap_giao_dich | Ghi entered_at và lọc dữ liệu theo ngày dự báo | `app/services/tx_service.py:create_transaction`; `app/domain/rules.py:as_of_entries`; BR06 |
| 02_activity_nhap_giao_dich | Nghi trùng và xác nhận ghi | `app/domain/rules.py:duplicate_ids`; `docs/rules/UC.md:UC02`; BR08 |
| 02_activity_nhap_giao_dich | Rà soát giao dịch | `app/domain/rules.py:review_reasons`; BR16 |
| 03_activity_du_bao_canh_bao_quyet_dinh | Dự báo tại mốc và đánh giá theta | `app/services/forecast_service.py:run_forecast`; `app/domain/forecasting.py:forecast_at`; BR09–BR11 |
| 03_activity_du_bao_canh_bao_quyet_dinh | Tạo cảnh báo, điều kiện phát lại | `app/services/alert_service.py:maybe_issue_alert`; `app/domain/alerts.py:threshold_reached`; `can_issue_alert`; BR12–BR13 |
| 03_activity_du_bao_canh_bao_quyet_dinh | Xác nhận/bác bỏ/hoãn; lý do bắt buộc; lưu quyết định | `app/domain/alerts.py:validate_decision`; `app/services/alert_service.py:decide_alert`; BR14–BR15 |
| 04_activity_dong_ky_doi_chieu | Đóng kỳ, tính hai định nghĩa vượt và phân loại kết quả | `app/services/close_service.py:close_period`; `app/domain/reconciliation.py:reconcile_period`; BR17–BR18 |
| 04_activity_dong_ky_doi_chieu | Ngày vượt đầu tiên và sai số dự báo | `app/domain/reconciliation.py:first_cross_day`; `reconcile_period`; BR18 |
| 05_sequence_nhap_giao_dich | UI → router → service → domain → DB | `web/js`; `app/routers/transactions.py:create`; `app/services/tx_service.py:create_transaction`; `app/domain/rules.py:validate_transaction`; BR05–BR08, BR16 |
| 06_sequence_chay_du_bao_canh_bao | UI → router → forecast service/domain → alert service/domain → DB | `web/js`; `app/routers/forecasts.py:run`; `app/services/forecast_service.py:run_forecast`; `app/domain/forecasting.py:forecast_at`; `app/services/alert_service.py:maybe_issue_alert`; `app/domain/alerts.py:threshold_reached`, `can_issue_alert`; BR09–BR13 |
| 07_sequence_quyet_dinh_canh_bao | UI → router → decision service/domain → DB | `web/js`; `app/routers/alerts.py:decide`; `app/services/alert_service.py:decide_alert`; `app/domain/alerts.py:validate_decision`; BR14–BR15 |
| 08_sequence_dong_ky | UI → router → close service/domain → DB | `web/js`; `app/routers/close.py:close`; `app/services/close_service.py:close_period`; `app/domain/reconciliation.py:reconcile_period`, `first_cross_day`; BR17–BR18 |


