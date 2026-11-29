# Từ điển dữ liệu (SQLAlchemy metadata)

Đối chiếu bằng SQLite tạm sau `alembic upgrade head`.

## `user`

| Tên | Kiểu | Ràng buộc | Mặc định | NULL | Diễn giải |
|---|---|---|---|---|---|
| `id` | `INTEGER` | PK | `—` | Không | Định danh nội bộ của người dùng. <br>Nguồn: `app/db/models.py:User` |
| `email` | `VARCHAR(320)` | UNIQUE | `—` | Không | Địa chỉ email dùng để đăng nhập và phải duy nhất. <br>Nguồn: `app/services/auth_service.py:register` |
| `password_hash` | `VARCHAR(255)` | — | `—` | Không | Bản băm mật khẩu; hệ thống không lưu mật khẩu thô. <br>Nguồn: `app/services/auth_service.py:register` |
| `created_at` | `DATETIME` | — | `utc_now()` | Không | Thời điểm tạo người dùng theo UTC. <br>Nguồn: `app/db/models.py:utc_now` |

## `budget_period`

| Tên | Kiểu | Ràng buộc | Mặc định | NULL | Diễn giải |
|---|---|---|---|---|---|
| `id` | `INTEGER` | PK | `—` | Không | Định danh kỳ ngân sách. <br>Nguồn: `app/db/models.py:BudgetPeriod` |
| `user_id` | `INTEGER` | INDEX, FK → user.id | `—` | Không | Định danh người sở hữu kỳ ngân sách. <br>Nguồn: `app/services/period_service.py` |
| `year` | `INTEGER` | CHECK ck_period_year | `—` | Không | Năm lịch của kỳ ngân sách. <br>Nguồn: `app/domain/rules.py:month_bounds` |
| `month` | `INTEGER` | CHECK ck_period_month | `—` | Không | Tháng lịch của kỳ, từ 1 đến 12. <br>Nguồn: `app/domain/rules.py:month_bounds` |
| `status` | `VARCHAR(16)` | — | `open` | Không | Trạng thái kỳ; mã tạo và đóng kỳ sử dụng open hoặc closed. <br>Nguồn: `app/services/period_service.py; app/services/close_service.py` |
| `simulated_today` | `DATE` | — | `—` | Có | Ngày mô phỏng hiện tại của kỳ nếu được thiết lập. <br>Nguồn: `app/db/models.py:BudgetPeriod` |
| `created_at` | `DATETIME` | — | `utc_now()` | Không | Thời điểm tạo kỳ theo UTC. <br>Nguồn: `app/db/models.py:utc_now` |

## `category`

| Tên | Kiểu | Ràng buộc | Mặc định | NULL | Diễn giải |
|---|---|---|---|---|---|
| `id` | `INTEGER` | PK | `—` | Không | Định danh nhóm chi. <br>Nguồn: `app/db/models.py:Category` |
| `user_id` | `INTEGER` | INDEX, FK → user.id | `—` | Không | Định danh người sở hữu nhóm chi. <br>Nguồn: `app/services/category_service.py:create_category` |
| `name` | `VARCHAR(120)` | — | `—` | Không | Tên nhóm chi do người dùng cung cấp. <br>Nguồn: `app/services/category_service.py:create_category` |
| `archived` | `BOOLEAN` | — | `False` | Không | Cờ cho biết nhóm chi đã được lưu trữ. <br>Nguồn: `app/services/category_service.py:archive_category` |

## `budget_limit`

| Tên | Kiểu | Ràng buộc | Mặc định | NULL | Diễn giải |
|---|---|---|---|---|---|
| `id` | `INTEGER` | PK, CHECK ck_limit_scope_category | `—` | Không | Định danh phiên bản hạn mức. <br>Nguồn: `app/db/models.py:BudgetLimit` |
| `period_id` | `INTEGER` | FK → budget_period.id | `—` | Không | Kỳ ngân sách áp dụng hạn mức. <br>Nguồn: `app/domain/rules.py:LimitVersion` |
| `category_id` | `INTEGER` | FK → category.id, CHECK ck_limit_scope_category | `—` | Có | Nhóm chi áp dụng; giá trị rỗng biểu thị hạn mức tổng. <br>Nguồn: `app/db/models.py:BudgetLimit` |
| `scope_key` | `INTEGER` | CHECK ck_limit_scope_category, CHECK ck_limit_scope | `0` | Không | Khóa phạm vi; 0 biểu thị tổng và số dương đối chiếu category_id. <br>Nguồn: `app/db/models.py:BudgetLimit` |
| `version` | `INTEGER` | CHECK ck_limit_version | `—` | Không | Số phiên bản hạn mức trong cùng phạm vi kỳ. <br>Nguồn: `app/domain/rules.py:next_limit_version` |
| `amount_vnd` | `INTEGER` | CHECK ck_limit_amount | `—` | Không | Giá trị hạn mức dương, tính bằng đồng Việt Nam. <br>Nguồn: `app/domain/rules.py:LimitVersion` |
| `effective_at` | `DATETIME` | — | `—` | Không | Thời điểm phiên bản hạn mức bắt đầu có hiệu lực. <br>Nguồn: `app/domain/rules.py:LimitVersion` |
| `note` | `VARCHAR(255)` | — | `—` | Có | Ghi chú tùy chọn gắn với phiên bản hạn mức. <br>Nguồn: `app/db/models.py:BudgetLimit` |

## `period_reconciliation`

| Tên | Kiểu | Ràng buộc | Mặc định | NULL | Diễn giải |
|---|---|---|---|---|---|
| `id` | `INTEGER` | PK | `—` | Không | Định danh kết quả đối chiếu kỳ. <br>Nguồn: `app/db/models.py:PeriodReconciliation` |
| `period_id` | `INTEGER` | UNIQUE, FK → budget_period.id | `—` | Không | Kỳ đã đóng được đối chiếu. <br>Nguồn: `app/services/close_service.py:close_period` |
| `total_vnd` | `INTEGER` | CHECK ck_reconciliation_total | `—` | Không | Tổng giao dịch thực tế của kỳ, tính bằng đồng Việt Nam. <br>Nguồn: `app/services/close_service.py:close_period` |
| `limit_close_vnd` | `INTEGER` | CHECK ck_reconciliation_total | `—` | Không | Hạn mức tại thời điểm đóng kỳ, tính bằng đồng Việt Nam. <br>Nguồn: `app/services/close_service.py:close_period` |
| `limit_alert_vnd` | `INTEGER` | CHECK ck_reconciliation_total | `—` | Có | Hạn mức tại thời điểm cảnh báo nếu xác định được, tính bằng đồng Việt Nam. <br>Nguồn: `app/services/close_service.py:close_period` |
| `exceed_close` | `BOOLEAN` | — | `—` | Không | Kết quả vượt theo hạn mức tại lúc đóng kỳ. <br>Nguồn: `app/domain/reconciliation.py:reconcile_period` |
| `exceed_alert` | `BOOLEAN` | — | `—` | Có | Kết quả vượt theo hạn mức tại lúc cảnh báo nếu xác định được. <br>Nguồn: `app/domain/reconciliation.py:reconcile_period` |
| `first_cross_day` | `INTEGER` | — | `—` | Có | Ngày đầu tiên tổng lũy kế vượt ngưỡng theo phép đối chiếu. <br>Nguồn: `app/domain/reconciliation.py:first_cross_day` |
| `missed` | `BOOLEAN` | — | `—` | Không | Cờ đánh dấu trường hợp bỏ sót cảnh báo theo phép đối chiếu. <br>Nguồn: `app/domain/reconciliation.py:reconcile_period` |
| `lead_days` | `INTEGER` | — | `—` | Không | Số ngày cảnh báo sớm theo kết quả đối chiếu. <br>Nguồn: `app/domain/reconciliation.py:reconcile_period` |
| `details` | `JSON` | — | `dict()` | Không | Thông tin chi tiết của phép đối chiếu ở dạng JSON. <br>Nguồn: `app/services/close_service.py:close_period` |
| `created_at` | `DATETIME` | — | `utc_now()` | Không | Thời điểm tạo kết quả đối chiếu theo UTC. <br>Nguồn: `app/db/models.py:utc_now` |

## `transaction`

| Tên | Kiểu | Ràng buộc | Mặc định | NULL | Diễn giải |
|---|---|---|---|---|---|
| `id` | `INTEGER` | PK | `—` | Không | Định danh giao dịch gốc. <br>Nguồn: `app/db/models.py:TransactionRecord` |
| `period_id` | `INTEGER` | FK → budget_period.id | `—` | Không | Kỳ ngân sách ghi nhận giao dịch. <br>Nguồn: `app/services/tx_service.py:create_transaction` |
| `category_id` | `INTEGER` | FK → category.id | `—` | Có | Nhóm chi của giao dịch nếu có. <br>Nguồn: `app/services/tx_service.py:create_transaction` |
| `txn_date` | `DATE` | — | `—` | Không | Ngày phát sinh giao dịch. <br>Nguồn: `app/domain/rules.py:LedgerVersion` |
| `entered_at` | `DATETIME` | — | `—` | Không | Thời điểm nhập giao dịch, dùng làm giới hạn dữ liệu theo mốc dự báo. <br>Nguồn: `app/domain/rules.py:as_of_entries` |
| `amount_vnd` | `INTEGER` | CHECK ck_transaction_amount | `—` | Không | Số tiền giao dịch dương, tính bằng đồng Việt Nam. <br>Nguồn: `app/domain/rules.py:positive_vnd` |
| `kind` | `VARCHAR(16)` | CHECK ck_transaction_kind | `expense` | Không | Loại giao dịch; mã được chấp nhận là expense hoặc income. <br>Nguồn: `app/domain/rules.py:validate_transaction` |
| `method` | `VARCHAR(80)` | — | `—` | Không | Phương thức giao dịch do người dùng ghi nhận. <br>Nguồn: `app/services/tx_service.py:create_transaction` |
| `review_status` | `VARCHAR(16)` | — | `none` | Không | Trạng thái rà soát; mã sử dụng là none, pending hoặc reviewed. <br>Nguồn: `app/services/tx_service.py:create_transaction; app/services/tx_service.py:mark_reviewed` |

## `forecast`

| Tên | Kiểu | Ràng buộc | Mặc định | NULL | Diễn giải |
|---|---|---|---|---|---|
| `id` | `INTEGER` | PK | `—` | Không | Định danh kết quả dự báo. <br>Nguồn: `app/db/models.py:Forecast` |
| `period_id` | `INTEGER` | FK → budget_period.id | `—` | Không | Kỳ ngân sách được dự báo. <br>Nguồn: `app/services/forecast_service.py` |
| `budget_limit_id` | `INTEGER` | FK → budget_limit.id | `—` | Không | Phiên bản hạn mức gắn với kết quả dự báo. <br>Nguồn: `app/db/models.py:Forecast` |
| `mark_day` | `INTEGER` | — | `—` | Không | Ngày mốc dự báo trong kỳ. <br>Nguồn: `app/config.py` |
| `data_as_of` | `DATE` | — | `—` | Không | Ngày giới hạn dữ liệu được dùng để lập dự báo. <br>Nguồn: `app/domain/forecasting.py:forecast_at` |
| `point_vnd` | `INTEGER` | CHECK ck_forecast_point | `—` | Không | Dự báo điểm tổng chi cuối kỳ, tính bằng đồng Việt Nam. <br>Nguồn: `app/domain/forecasting.py:ForecastResult` |
| `lo80_vnd` | `INTEGER` | CHECK ck_forecast_interval | `—` | Không | Cận dưới khoảng dự báo danh nghĩa 80%, tính bằng đồng Việt Nam. <br>Nguồn: `src/ngansach/models/probabilistic.py:fit_probabilistic` |
| `hi80_vnd` | `INTEGER` | CHECK ck_forecast_interval | `—` | Không | Cận trên khoảng dự báo danh nghĩa 80%, tính bằng đồng Việt Nam. <br>Nguồn: `src/ngansach/models/probabilistic.py:fit_probabilistic` |
| `lo90_vnd` | `INTEGER` | CHECK ck_forecast_interval | `—` | Có | Cận dưới khoảng dự báo danh nghĩa 90% nếu có, tính bằng đồng Việt Nam. <br>Nguồn: `src/ngansach/models/probabilistic.py:fit_probabilistic` |
| `hi90_vnd` | `INTEGER` | CHECK ck_forecast_interval | `—` | Có | Cận trên khoảng dự báo danh nghĩa 90% nếu có, tính bằng đồng Việt Nam. <br>Nguồn: `src/ngansach/models/probabilistic.py:fit_probabilistic` |
| `p_exceed` | `FLOAT` | — | `—` | Có | Xác suất dự báo vượt hạn mức nếu phương pháp cung cấp giá trị này. <br>Nguồn: `app/services/forecast_service.py` |
| `method` | `VARCHAR(80)` | — | `—` | Không | Tên phương pháp được lưu cùng dự báo. <br>Nguồn: `app/services/forecast_service.py` |
| `confidence` | `VARCHAR(32)` | — | `—` | Không | Nhãn mức tin cậy do phương pháp ghi nhận. <br>Nguồn: `app/db/models.py:Forecast` |
| `details` | `JSON` | — | `dict()` | Không | Thông tin chi tiết hoặc giải thích dự báo được lưu dạng JSON. <br>Nguồn: `app/services/forecast_service.py` |
| `created_at` | `DATETIME` | — | `utc_now()` | Không | Thời điểm tạo dự báo theo UTC. <br>Nguồn: `app/db/models.py:utc_now` |

## `transaction_revision`

| Tên | Kiểu | Ràng buộc | Mặc định | NULL | Diễn giải |
|---|---|---|---|---|---|
| `id` | `INTEGER` | PK | `—` | Không | Định danh bản ghi sửa đổi giao dịch. <br>Nguồn: `app/db/models.py:TransactionRevision` |
| `transaction_id` | `INTEGER` | FK → transaction.id | `—` | Không | Giao dịch gốc được bản ghi này sửa đổi. <br>Nguồn: `app/domain/rules.py:next_transaction_revision` |
| `version` | `INTEGER` | CHECK ck_revision_version | `—` | Không | Số thứ tự bản sửa đổi sau phiên bản giao dịch gốc. <br>Nguồn: `app/domain/rules.py:next_transaction_revision` |
| `txn_date` | `DATE` | — | `—` | Không | Ngày giao dịch được lưu tại phiên bản sửa đổi. <br>Nguồn: `app/domain/rules.py:LedgerVersion` |
| `entered_at` | `DATETIME` | — | `—` | Không | Thời điểm nhập phiên bản sửa đổi. <br>Nguồn: `app/domain/rules.py:LedgerVersion` |
| `amount_vnd` | `INTEGER` | CHECK ck_revision_amount | `—` | Không | Số tiền dương của phiên bản giao dịch, tính bằng đồng Việt Nam. <br>Nguồn: `app/domain/rules.py:positive_vnd` |
| `kind` | `VARCHAR(16)` | CHECK ck_revision_kind | `expense` | Không | Loại giao dịch; mã được chấp nhận là expense hoặc income. <br>Nguồn: `app/domain/rules.py:validate_transaction` |
| `category_id` | `INTEGER` | FK → category.id | `—` | Có | Nhóm chi của phiên bản giao dịch nếu có. <br>Nguồn: `app/db/models.py:TransactionRevision` |
| `is_deleted` | `BOOLEAN` | — | `False` | Không | Cờ đánh dấu sự kiện xóa mềm giao dịch. <br>Nguồn: `app/services/tx_service.py:revise_transaction` |
| `reason` | `VARCHAR(500)` | — | `—` | Không | Lý do người dùng cung cấp khi sửa hoặc xóa giao dịch. <br>Nguồn: `app/domain/rules.py:validate_revision` |

## `alert`

| Tên | Kiểu | Ràng buộc | Mặc định | NULL | Diễn giải |
|---|---|---|---|---|---|
| `id` | `INTEGER` | PK | `—` | Không | Định danh cảnh báo. <br>Nguồn: `app/db/models.py:Alert` |
| `period_id` | `INTEGER` | FK → budget_period.id | `—` | Không | Kỳ ngân sách chứa cảnh báo. <br>Nguồn: `app/services/alert_service.py:maybe_issue_alert` |
| `forecast_id` | `INTEGER` | FK → forecast.id | `—` | Không | Dự báo làm căn cứ phát cảnh báo. <br>Nguồn: `app/services/alert_service.py:maybe_issue_alert` |
| `budget_limit_id` | `INTEGER` | FK → budget_limit.id | `—` | Không | Phiên bản hạn mức được cảnh báo tham chiếu. <br>Nguồn: `app/services/alert_service.py:maybe_issue_alert` |
| `status` | `VARCHAR(16)` | — | `open` | Không | Trạng thái cảnh báo; mã sử dụng là open, deferred hoặc resolved. <br>Nguồn: `app/services/alert_service.py` |
| `issued_on` | `DATE` | — | `—` | Không | Ngày phát hành cảnh báo. <br>Nguồn: `app/services/alert_service.py:maybe_issue_alert` |
| `forecast_vnd` | `INTEGER` | CHECK ck_alert_amount | `—` | Không | Dự báo điểm được đóng băng trong cảnh báo, tính bằng đồng Việt Nam. <br>Nguồn: `app/services/alert_service.py:maybe_issue_alert` |
| `limit_vnd` | `INTEGER` | CHECK ck_alert_amount | `—` | Không | Hạn mức được đóng băng trong cảnh báo, tính bằng đồng Việt Nam. <br>Nguồn: `app/services/alert_service.py:maybe_issue_alert` |
| `p_exceed` | `FLOAT` | — | `—` | Có | Xác suất vượt được lưu cùng cảnh báo nếu có. <br>Nguồn: `app/services/alert_service.py:maybe_issue_alert` |
| `details` | `JSON` | — | `dict()` | Không | Giải thích và dữ liệu chi tiết của cảnh báo ở dạng JSON. <br>Nguồn: `app/domain/alerts.py:alert_content` |

## `decision`

| Tên | Kiểu | Ràng buộc | Mặc định | NULL | Diễn giải |
|---|---|---|---|---|---|
| `id` | `INTEGER` | PK | `—` | Không | Định danh quyết định của người dùng. <br>Nguồn: `app/db/models.py:Decision` |
| `alert_id` | `INTEGER` | INDEX, FK → alert.id | `—` | Không | Cảnh báo được người dùng xử lý. <br>Nguồn: `app/services/alert_service.py:decide_alert` |
| `choice` | `VARCHAR(16)` | — | `—` | Không | Lựa chọn được chấp nhận: confirm, reject hoặc defer. <br>Nguồn: `app/domain/alerts.py:validate_decision` |
| `action` | `VARCHAR(32)` | — | `—` | Không | Hành động được chấp nhận: postpone_spending, adjust_limit hoặc keep. <br>Nguồn: `app/domain/alerts.py:validate_decision` |
| `reason` | `VARCHAR(500)` | — | `—` | Có | Lý do quyết định; bắt buộc khi lựa chọn reject. <br>Nguồn: `app/domain/alerts.py:validate_decision` |
| `new_limit_id` | `INTEGER` | FK → budget_limit.id | `—` | Có | Phiên bản hạn mức mới nếu quyết định điều chỉnh hạn mức. <br>Nguồn: `app/services/alert_service.py:decide_alert` |
| `created_at` | `DATETIME` | — | `utc_now()` | Không | Thời điểm ghi quyết định theo UTC. <br>Nguồn: `app/db/models.py:utc_now` |

## Trigger chỉ-thêm-dòng

| Tên | Bảng | Thao tác bị chặn |
|---|---|---|
| `forbid_budget_limit_delete` | `budget_limit` | DELETE |
| `forbid_budget_limit_update` | `budget_limit` | UPDATE |
| `forbid_decision_delete` | `decision` | DELETE |
| `forbid_decision_update` | `decision` | UPDATE |
| `forbid_transaction_revision_delete` | `transaction_revision` | DELETE |
| `forbid_transaction_revision_update` | `transaction_revision` | UPDATE |
