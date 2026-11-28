# Từ điển dữ liệu (SQLAlchemy metadata)

Đối chiếu bằng SQLite tạm sau `alembic upgrade head`.

## `user`

| Tên | Kiểu | Ràng buộc | Mặc định | NULL | Diễn giải |
|---|---|---|---|---|---|
| `id` | `INTEGER` | PK | `—` | Không | ??nh danh n?i b? ng??i d?ng. <br>Nguồn: `app/db/models.py:User` |
| `email` | `VARCHAR(320)` | UNIQUE | `—` | Không | ??a ch? email d?ng ?? ??ng nh?p; ph?i duy nh?t. <br>Nguồn: `app/services/auth_service.py:register` |
| `password_hash` | `VARCHAR(255)` | — | `—` | Không | B?n b?m m?t kh?u, kh?ng l?u m?t kh?u th?. <br>Nguồn: `app/services/auth_service.py:register` |
| `created_at` | `DATETIME` | — | `<function utc_now at 0x0000020F86070400>` | Không | Th?i ?i?m t?o ng??i d?ng theo UTC. <br>Nguồn: `app/db/models.py:utc_now` |

## `budget_period`

| Tên | Kiểu | Ràng buộc | Mặc định | NULL | Diễn giải |
|---|---|---|---|---|---|
| `id` | `INTEGER` | PK | `—` | Không | ??nh danh k? ng?n s?ch. <br>Nguồn: `app/db/models.py:BudgetPeriod` |
| `user_id` | `INTEGER` | INDEX, FK → user.id | `—` | Không | Ng??i s? h?u k? ng?n s?ch. <br>Nguồn: `app/services/period_service.py` |
| `year` | `INTEGER` | CHECK ck_period_year | `—` | Không | N?m l?ch c?a k? ng?n s?ch. <br>Nguồn: `app/domain/rules.py:month_bounds` |
| `month` | `INTEGER` | CHECK ck_period_month | `—` | Không | Th?ng l?ch c?a k? ng?n s?ch, t? 1 ??n 12. <br>Nguồn: `app/domain/rules.py:month_bounds` |
| `status` | `VARCHAR(16)` | — | `open` | Không | Tr?ng th?i k?; m? t?o k? ? tr?ng th?i open v? ??ng k? th?nh closed. <br>Nguồn: `app/services/period_service.py; app/services/close_service.py` |
| `simulated_today` | `DATE` | — | `—` | Có | Ng?y hi?n t?i m? ph?ng c?a k? n?u ???c thi?t l?p. <br>Nguồn: `app/db/models.py:BudgetPeriod` |
| `created_at` | `DATETIME` | — | `<function utc_now at 0x0000020F86071300>` | Không | Th?i ?i?m t?o k? theo UTC. <br>Nguồn: `app/db/models.py:utc_now` |

## `category`

| Tên | Kiểu | Ràng buộc | Mặc định | NULL | Diễn giải |
|---|---|---|---|---|---|
| `id` | `INTEGER` | PK | `—` | Không | ??nh danh nh?m chi. <br>Nguồn: `app/db/models.py:Category` |
| `user_id` | `INTEGER` | INDEX, FK → user.id | `—` | Không | Ng??i s? h?u nh?m chi. <br>Nguồn: `app/services/category_service.py:create_category` |
| `name` | `VARCHAR(120)` | — | `—` | Không | T?n nh?m chi do ng??i d?ng cung c?p. <br>Nguồn: `app/services/category_service.py:create_category` |
| `archived` | `BOOLEAN` | — | `False` | Không | ??nh d?u nh?m chi ?? l?u tr?. <br>Nguồn: `app/services/category_service.py:archive_category` |

## `budget_limit`

| Tên | Kiểu | Ràng buộc | Mặc định | NULL | Diễn giải |
|---|---|---|---|---|---|
| `id` | `INTEGER` | PK, CHECK ck_limit_scope_category | `—` | Không | ??nh danh phi?n b?n h?n m?c. <br>Nguồn: `app/db/models.py:BudgetLimit` |
| `period_id` | `INTEGER` | FK → budget_period.id | `—` | Không | K? ?p d?ng h?n m?c. <br>Nguồn: `app/domain/rules.py:LimitVersion` |
| `category_id` | `INTEGER` | FK → category.id, CHECK ck_limit_scope_category | `—` | Có | Nh?m chi ?p d?ng; NULL bi?u th? h?n m?c t?ng. <br>Nguồn: `app/db/models.py:BudgetLimit` |
| `scope_key` | `INTEGER` | CHECK ck_limit_scope_category, CHECK ck_limit_scope | `0` | Không | Kh?a ph?m vi h?n m?c; 0 l? t?ng, gi? tr? d??ng kh?p category_id. <br>Nguồn: `app/db/models.py:ck_limit_scope_category` |
| `version` | `INTEGER` | CHECK ck_limit_version | `—` | Không | S? phi?n b?n h?n m?c trong c?ng ph?m vi k?. <br>Nguồn: `app/domain/rules.py:next_limit_version` |
| `amount_vnd` | `INTEGER` | CHECK ck_limit_amount | `—` | Không | Gi? tr? h?n m?c d??ng, t?nh b?ng ??ng VND. <br>Nguồn: `app/domain/rules.py:LimitVersion` |
| `effective_at` | `DATETIME` | — | `—` | Không | Th?i ?i?m phi?n b?n h?n m?c b?t ??u c? hi?u l?c. <br>Nguồn: `app/domain/rules.py:LimitVersion` |
| `note` | `VARCHAR(255)` | — | `—` | Có | Ghi ch? t?y ch?n c?a phi?n b?n h?n m?c. <br>Nguồn: `app/db/models.py:BudgetLimit` |

## `period_reconciliation`

| Tên | Kiểu | Ràng buộc | Mặc định | NULL | Diễn giải |
|---|---|---|---|---|---|
| `id` | `INTEGER` | PK | `—` | Không | ??nh danh k?t qu? ??i chi?u k?. <br>Nguồn: `app/db/models.py:PeriodReconciliation` |
| `period_id` | `INTEGER` | UNIQUE, FK → budget_period.id | `—` | Không | K? ?? ??ng ???c ??i chi?u. <br>Nguồn: `app/services/close_service.py:close_period` |
| `total_vnd` | `INTEGER` | CHECK ck_reconciliation_total | `—` | Không | T?ng giao d?ch th?c t? c?a k?, t?nh b?ng VND. <br>Nguồn: `app/services/close_service.py:close_period` |
| `limit_close_vnd` | `INTEGER` | CHECK ck_reconciliation_total | `—` | Không | H?n m?c t?i th?i ?i?m ??ng k?, VND. <br>Nguồn: `app/services/close_service.py:close_period` |
| `limit_alert_vnd` | `INTEGER` | CHECK ck_reconciliation_total | `—` | Có | H?n m?c t?i th?i ?i?m c?nh b?o n?u c?, VND. <br>Nguồn: `app/services/close_service.py:close_period` |
| `exceed_close` | `BOOLEAN` | — | `—` | Không | K?t qu? v??t theo h?n m?c l?c ??ng k?. <br>Nguồn: `app/domain/reconciliation.py:reconcile_period` |
| `exceed_alert` | `BOOLEAN` | — | `—` | Có | K?t qu? v??t theo h?n m?c l?c c?nh b?o n?u x?c ??nh ???c. <br>Nguồn: `app/domain/reconciliation.py:reconcile_period` |
| `first_cross_day` | `INTEGER` | — | `—` | Có | Ng?y ??u ti?n t?ng l?y k? v??t ng??ng theo ??i chi?u. <br>Nguồn: `app/domain/reconciliation.py:first_cross_day` |
| `missed` | `BOOLEAN` | — | `—` | Không | ??nh d?u tr??ng h?p b? s?t c?nh b?o theo quy t?c ??i chi?u. <br>Nguồn: `app/domain/reconciliation.py:reconcile_period` |
| `lead_days` | `INTEGER` | — | `—` | Không | S? ng?y b?o tr??c theo k?t qu? ??i chi?u. <br>Nguồn: `app/domain/reconciliation.py:reconcile_period` |
| `details` | `JSON` | — | `<function dict at 0x0000020F86150540>` | Không | Chi ti?t ??i chi?u d?ng JSON. <br>Nguồn: `app/services/close_service.py:close_period` |
| `created_at` | `DATETIME` | — | `<function utc_now at 0x0000020F86150A40>` | Không | Th?i ?i?m t?o ??i chi?u theo UTC. <br>Nguồn: `app/db/models.py:utc_now` |

## `transaction`

| Tên | Kiểu | Ràng buộc | Mặc định | NULL | Diễn giải |
|---|---|---|---|---|---|
| `id` | `INTEGER` | PK | `—` | Không | ??nh danh giao d?ch g?c. <br>Nguồn: `app/db/models.py:TransactionRecord` |
| `period_id` | `INTEGER` | FK → budget_period.id | `—` | Không | K? ng?n s?ch ghi nh?n giao d?ch. <br>Nguồn: `app/services/tx_service.py:create_transaction` |
| `category_id` | `INTEGER` | FK → category.id | `—` | Có | Nh?m chi c?a giao d?ch n?u c?. <br>Nguồn: `app/services/tx_service.py:create_transaction` |
| `txn_date` | `DATE` | — | `—` | Không | Ng?y ph?t sinh giao d?ch. <br>Nguồn: `app/domain/rules.py:LedgerVersion` |
| `entered_at` | `DATETIME` | — | `—` | Không | Th?i ?i?m giao d?ch ???c nh?p; d?ng gi?i h?n d? li?u theo ng?y d? b?o. <br>Nguồn: `app/domain/rules.py:as_of_entries` |
| `amount_vnd` | `INTEGER` | CHECK ck_transaction_amount | `—` | Không | S? ti?n giao d?ch d??ng, t?nh b?ng VND. <br>Nguồn: `app/domain/rules.py:positive_vnd` |
| `kind` | `VARCHAR(16)` | CHECK ck_transaction_kind | `expense` | Không | Lo?i giao d?ch ???c ph?p: expense ho?c income. <br>Nguồn: `app/domain/rules.py:validate_transaction` |
| `method` | `VARCHAR(80)` | — | `—` | Không | Ph??ng th?c giao d?ch do ng??i d?ng ghi nh?n. <br>Nguồn: `app/services/tx_service.py:create_transaction` |
| `review_status` | `VARCHAR(16)` | — | `none` | Không | Tr?ng th?i r? so?t; m? s? d?ng none, pending, reviewed. <br>Nguồn: `app/services/tx_service.py:create_transaction; mark_reviewed` |

## `forecast`

| Tên | Kiểu | Ràng buộc | Mặc định | NULL | Diễn giải |
|---|---|---|---|---|---|
| `id` | `INTEGER` | PK | `—` | Không | ??nh danh k?t qu? d? b?o. <br>Nguồn: `app/db/models.py:Forecast` |
| `period_id` | `INTEGER` | FK → budget_period.id | `—` | Không | K? ???c d? b?o. <br>Nguồn: `app/services/forecast_service.py` |
| `budget_limit_id` | `INTEGER` | FK → budget_limit.id | `—` | Không | Phi?n b?n h?n m?c g?n v?i k?t qu? d? b?o. <br>Nguồn: `app/db/models.py:Forecast` |
| `mark_day` | `INTEGER` | — | `—` | Không | Ng?y m?c c?a d? b?o trong k?. <br>Nguồn: `app/config.py` |
| `data_as_of` | `DATE` | — | `—` | Không | Ng?y gi?i h?n d? li?u ???c d?ng ?? d? b?o. <br>Nguồn: `app/domain/forecasting.py:forecast_at` |
| `point_vnd` | `INTEGER` | CHECK ck_forecast_point | `—` | Không | D? b?o ?i?m t?ng chi cu?i k?, t?nh b?ng VND. <br>Nguồn: `app/domain/forecasting.py:ForecastResult` |
| `lo80_vnd` | `INTEGER` | CHECK ck_forecast_interval | `—` | Không | C?n d??i kho?ng d? b?o danh ngh?a 80%, VND. <br>Nguồn: `src/ngansach/models/probabilistic.py:fit_probabilistic` |
| `hi80_vnd` | `INTEGER` | CHECK ck_forecast_interval | `—` | Không | C?n tr?n kho?ng d? b?o danh ngh?a 80%, VND. <br>Nguồn: `src/ngansach/models/probabilistic.py:fit_probabilistic` |
| `lo90_vnd` | `INTEGER` | CHECK ck_forecast_interval | `—` | Có | C?n d??i kho?ng d? b?o danh ngh?a 90%, VND khi c?. <br>Nguồn: `src/ngansach/models/probabilistic.py:fit_probabilistic` |
| `hi90_vnd` | `INTEGER` | CHECK ck_forecast_interval | `—` | Có | C?n tr?n kho?ng d? b?o danh ngh?a 90%, VND khi c?. <br>Nguồn: `src/ngansach/models/probabilistic.py:fit_probabilistic` |
| `p_exceed` | `FLOAT` | — | `—` | Có | X?c su?t d? b?o v??t h?n m?c n?u m? h?nh cung c?p. <br>Nguồn: `app/services/forecast_service.py` |
| `method` | `VARCHAR(80)` | — | `—` | Không | T?n ph??ng ph?p t?o d? b?o. <br>Nguồn: `app/services/forecast_service.py` |
| `confidence` | `VARCHAR(32)` | — | `—` | Không | Nh?n m?c tin c?y do ph??ng ph?p l?u l?i. <br>Nguồn: `app/db/models.py:Forecast` |
| `details` | `JSON` | — | `<function dict at 0x0000020F860E4220>` | Không | D? li?u gi?i th?ch/chi ti?t d? b?o d?ng JSON. <br>Nguồn: `app/services/forecast_service.py` |
| `created_at` | `DATETIME` | — | `<function utc_now at 0x0000020F860E4540>` | Không | Th?i ?i?m t?o d? b?o theo UTC. <br>Nguồn: `app/db/models.py:utc_now` |

## `transaction_revision`

| Tên | Kiểu | Ràng buộc | Mặc định | NULL | Diễn giải |
|---|---|---|---|---|---|
| `id` | `INTEGER` | PK | `—` | Không | ??nh danh b?n ghi s?a ??i giao d?ch. <br>Nguồn: `app/db/models.py:TransactionRevision` |
| `transaction_id` | `INTEGER` | FK → transaction.id | `—` | Không | Giao d?ch g?c ???c s?a ??i. <br>Nguồn: `app/domain/rules.py:next_transaction_revision` |
| `version` | `INTEGER` | CHECK ck_revision_version | `—` | Không | S? phi?n b?n s?a ??i, b?t ??u sau phi?n b?n g?c. <br>Nguồn: `app/domain/rules.py:next_transaction_revision` |
| `txn_date` | `DATE` | — | `—` | Không | Ng?y ph?t sinh ???c l?u trong b?n s?a ??i. <br>Nguồn: `app/domain/rules.py:LedgerVersion` |
| `entered_at` | `DATETIME` | — | `—` | Không | Th?i ?i?m b?n s?a ??i ???c nh?p. <br>Nguồn: `app/domain/rules.py:LedgerVersion` |
| `amount_vnd` | `INTEGER` | CHECK ck_revision_amount | `—` | Không | S? ti?n d??ng c?a phi?n b?n giao d?ch, t?nh b?ng VND. <br>Nguồn: `app/domain/rules.py:positive_vnd` |
| `kind` | `VARCHAR(16)` | CHECK ck_revision_kind | `expense` | Không | Lo?i giao d?ch ???c ph?p: expense ho?c income. <br>Nguồn: `app/domain/rules.py:validate_transaction` |
| `category_id` | `INTEGER` | FK → category.id | `—` | Có | Nh?m chi c?a phi?n b?n giao d?ch n?u c?. <br>Nguồn: `app/db/models.py:TransactionRevision` |
| `is_deleted` | `BOOLEAN` | — | `False` | Không | ??nh d?u s? ki?n x?a m?m giao d?ch. <br>Nguồn: `app/services/tx_service.py:revise_transaction` |
| `reason` | `VARCHAR(500)` | — | `—` | Không | L? do ng??i d?ng cung c?p khi s?a/x?a giao d?ch. <br>Nguồn: `app/domain/rules.py:validate_revision` |

## `alert`

| Tên | Kiểu | Ràng buộc | Mặc định | NULL | Diễn giải |
|---|---|---|---|---|---|
| `id` | `INTEGER` | PK | `—` | Không | ??nh danh c?nh b?o. <br>Nguồn: `app/db/models.py:Alert` |
| `period_id` | `INTEGER` | FK → budget_period.id | `—` | Không | K? ng?n s?ch c?a c?nh b?o. <br>Nguồn: `app/services/alert_service.py:maybe_issue_alert` |
| `forecast_id` | `INTEGER` | FK → forecast.id | `—` | Không | D? b?o l?m c?n c? c?nh b?o. <br>Nguồn: `app/services/alert_service.py:maybe_issue_alert` |
| `budget_limit_id` | `INTEGER` | FK → budget_limit.id | `—` | Không | Phi?n b?n h?n m?c ???c c?nh b?o tham chi?u. <br>Nguồn: `app/services/alert_service.py:maybe_issue_alert` |
| `status` | `VARCHAR(16)` | — | `open` | Không | Tr?ng th?i c?nh b?o; open, deferred ho?c resolved. <br>Nguồn: `app/services/alert_service.py` |
| `issued_on` | `DATE` | — | `—` | Không | Ng?y ph?t h?nh c?nh b?o. <br>Nguồn: `app/services/alert_service.py:maybe_issue_alert` |
| `forecast_vnd` | `INTEGER` | CHECK ck_alert_amount | `—` | Không | D? b?o ?i?m ???c ??ng b?ng trong c?nh b?o, VND. <br>Nguồn: `app/services/alert_service.py:maybe_issue_alert` |
| `limit_vnd` | `INTEGER` | CHECK ck_alert_amount | `—` | Không | H?n m?c ???c ??ng b?ng trong c?nh b?o, VND. <br>Nguồn: `app/services/alert_service.py:maybe_issue_alert` |
| `p_exceed` | `FLOAT` | — | `—` | Có | X?c su?t v??t ???c l?u c?ng c?nh b?o n?u c?. <br>Nguồn: `app/services/alert_service.py:maybe_issue_alert` |
| `details` | `JSON` | — | `<function dict at 0x0000020F860E5D00>` | Không | Gi?i th?ch v? d? li?u chi ti?t c?a c?nh b?o d?ng JSON. <br>Nguồn: `app/services/alert_service.py:alert_content` |

## `decision`

| Tên | Kiểu | Ràng buộc | Mặc định | NULL | Diễn giải |
|---|---|---|---|---|---|
| `id` | `INTEGER` | PK | `—` | Không | ??nh danh quy?t ??nh c?a ng??i d?ng. <br>Nguồn: `app/db/models.py:Decision` |
| `alert_id` | `INTEGER` | INDEX, FK → alert.id | `—` | Không | C?nh b?o ???c ng??i d?ng x? l?. <br>Nguồn: `app/services/alert_service.py:decide_alert` |
| `choice` | `VARCHAR(16)` | — | `—` | Không | L?a ch?n ???c ph?p: confirm, reject ho?c defer. <br>Nguồn: `app/domain/alerts.py:validate_decision` |
| `action` | `VARCHAR(32)` | — | `—` | Không | H?nh ??ng ???c ph?p: postpone_spending, adjust_limit ho?c keep. <br>Nguồn: `app/domain/alerts.py:validate_decision` |
| `reason` | `VARCHAR(500)` | — | `—` | Có | L? do quy?t ??nh; b?t bu?c khi reject. <br>Nguồn: `app/domain/alerts.py:validate_decision` |
| `new_limit_id` | `INTEGER` | FK → budget_limit.id | `—` | Có | Phi?n b?n h?n m?c m?i n?u quy?t ??nh ?i?u ch?nh h?n m?c. <br>Nguồn: `app/services/alert_service.py:decide_alert` |
| `created_at` | `DATETIME` | — | `<function utc_now at 0x0000020F8612F380>` | Không | Th?i ?i?m ghi quy?t ??nh theo UTC. <br>Nguồn: `app/db/models.py:utc_now` |

## Trigger chỉ-thêm-dòng

| Tên | Bảng | Thao tác bị chặn |
|---|---|---|
| `forbid_budget_limit_delete` | `budget_limit` | DELETE |
| `forbid_budget_limit_update` | `budget_limit` | UPDATE |
| `forbid_decision_delete` | `decision` | DELETE |
| `forbid_decision_update` | `decision` | UPDATE |
| `forbid_transaction_revision_delete` | `transaction_revision` | DELETE |
| `forbid_transaction_revision_update` | `transaction_revision` | UPDATE |
