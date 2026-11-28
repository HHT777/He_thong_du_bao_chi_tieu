# Từ điển dữ liệu (SQLAlchemy metadata)

Đối chiếu bằng SQLite tạm sau `alembic upgrade head`.

## `user`

| Tên | Kiểu | Ràng buộc | Mặc định | NULL | Diễn giải |
|---|---|---|---|---|---|
| `id` | `INTEGER` | PK | `—` | Không | BR19: owner of periods and categories. |
| `email` | `VARCHAR(320)` | UNIQUE | `—` | Không | chưa có diễn giải |
| `password_hash` | `VARCHAR(255)` | — | `—` | Không | chưa có diễn giải |
| `created_at` | `DATETIME` | — | `<function utc_now at 0x00000271FDF97060>` | Không | chưa có diễn giải |

## `budget_period`

| Tên | Kiểu | Ràng buộc | Mặc định | NULL | Diễn giải |
|---|---|---|---|---|---|
| `id` | `INTEGER` | PK | `—` | Không | BR01: one calendar month per user. |
| `user_id` | `INTEGER` | INDEX, FK → user.id | `—` | Không | chưa có diễn giải |
| `year` | `INTEGER` | CHECK ck_period_year | `—` | Không | chưa có diễn giải |
| `month` | `INTEGER` | CHECK ck_period_month | `—` | Không | chưa có diễn giải |
| `status` | `VARCHAR(16)` | — | `open` | Không | chưa có diễn giải |
| `simulated_today` | `DATE` | — | `—` | Có | chưa có diễn giải |
| `created_at` | `DATETIME` | — | `<function utc_now at 0x00000271FDF97D80>` | Không | chưa có diễn giải |

## `category`

| Tên | Kiểu | Ràng buộc | Mặc định | NULL | Diễn giải |
|---|---|---|---|---|---|
| `id` | `INTEGER` | PK | `—` | Không | BR02: optional user-owned expense category. |
| `user_id` | `INTEGER` | INDEX, FK → user.id | `—` | Không | chưa có diễn giải |
| `name` | `VARCHAR(120)` | — | `—` | Không | chưa có diễn giải |
| `archived` | `BOOLEAN` | — | `False` | Không | chưa có diễn giải |

## `budget_limit`

| Tên | Kiểu | Ràng buộc | Mặc định | NULL | Diễn giải |
|---|---|---|---|---|---|
| `id` | `INTEGER` | PK, CHECK ck_limit_scope_category | `—` | Không | BR03: immutable total or category limit version. |
| `period_id` | `INTEGER` | FK → budget_period.id | `—` | Không | chưa có diễn giải |
| `category_id` | `INTEGER` | FK → category.id, CHECK ck_limit_scope_category | `—` | Có | chưa có diễn giải |
| `scope_key` | `INTEGER` | CHECK ck_limit_scope, CHECK ck_limit_scope_category | `0` | Không | chưa có diễn giải |
| `version` | `INTEGER` | CHECK ck_limit_version | `—` | Không | chưa có diễn giải |
| `amount_vnd` | `INTEGER` | CHECK ck_limit_amount | `—` | Không | chưa có diễn giải |
| `effective_at` | `DATETIME` | — | `—` | Không | chưa có diễn giải |
| `note` | `VARCHAR(255)` | — | `—` | Có | chưa có diễn giải |

## `period_reconciliation`

| Tên | Kiểu | Ràng buộc | Mặc định | NULL | Diễn giải |
|---|---|---|---|---|---|
| `id` | `INTEGER` | PK | `—` | Không | BR17, BR18: frozen close result with both exceed definitions. |
| `period_id` | `INTEGER` | UNIQUE, FK → budget_period.id | `—` | Không | chưa có diễn giải |
| `total_vnd` | `INTEGER` | CHECK ck_reconciliation_total | `—` | Không | chưa có diễn giải |
| `limit_close_vnd` | `INTEGER` | CHECK ck_reconciliation_total | `—` | Không | chưa có diễn giải |
| `limit_alert_vnd` | `INTEGER` | CHECK ck_reconciliation_total | `—` | Có | chưa có diễn giải |
| `exceed_close` | `BOOLEAN` | — | `—` | Không | chưa có diễn giải |
| `exceed_alert` | `BOOLEAN` | — | `—` | Có | chưa có diễn giải |
| `first_cross_day` | `INTEGER` | — | `—` | Có | chưa có diễn giải |
| `missed` | `BOOLEAN` | — | `—` | Không | chưa có diễn giải |
| `lead_days` | `INTEGER` | — | `—` | Không | chưa có diễn giải |
| `details` | `JSON` | — | `<function dict at 0x00000271FE05B1A0>` | Không | chưa có diễn giải |
| `created_at` | `DATETIME` | — | `<function utc_now at 0x00000271FE05B6A0>` | Không | chưa có diễn giải |

## `transaction`

| Tên | Kiểu | Ràng buộc | Mặc định | NULL | Diễn giải |
|---|---|---|---|---|---|
| `id` | `INTEGER` | PK | `—` | Không | BR05, BR06: original transaction and separately stored entry time. |
| `period_id` | `INTEGER` | FK → budget_period.id | `—` | Không | chưa có diễn giải |
| `category_id` | `INTEGER` | FK → category.id | `—` | Có | chưa có diễn giải |
| `txn_date` | `DATE` | — | `—` | Không | chưa có diễn giải |
| `entered_at` | `DATETIME` | — | `—` | Không | chưa có diễn giải |
| `amount_vnd` | `INTEGER` | CHECK ck_transaction_amount | `—` | Không | chưa có diễn giải |
| `kind` | `VARCHAR(16)` | CHECK ck_transaction_kind | `expense` | Không | chưa có diễn giải |
| `method` | `VARCHAR(80)` | — | `—` | Không | chưa có diễn giải |
| `review_status` | `VARCHAR(16)` | — | `none` | Không | chưa có diễn giải |

## `forecast`

| Tên | Kiểu | Ràng buộc | Mặc định | NULL | Diễn giải |
|---|---|---|---|---|---|
| `id` | `INTEGER` | PK | `—` | Không | BR09, BR10: checkpoint result tied to a limit version. |
| `period_id` | `INTEGER` | FK → budget_period.id | `—` | Không | chưa có diễn giải |
| `budget_limit_id` | `INTEGER` | FK → budget_limit.id | `—` | Không | chưa có diễn giải |
| `mark_day` | `INTEGER` | — | `—` | Không | chưa có diễn giải |
| `data_as_of` | `DATE` | — | `—` | Không | chưa có diễn giải |
| `point_vnd` | `INTEGER` | CHECK ck_forecast_point | `—` | Không | chưa có diễn giải |
| `lo80_vnd` | `INTEGER` | CHECK ck_forecast_interval | `—` | Không | chưa có diễn giải |
| `hi80_vnd` | `INTEGER` | CHECK ck_forecast_interval | `—` | Không | chưa có diễn giải |
| `lo90_vnd` | `INTEGER` | CHECK ck_forecast_interval | `—` | Có | chưa có diễn giải |
| `hi90_vnd` | `INTEGER` | CHECK ck_forecast_interval | `—` | Có | chưa có diễn giải |
| `p_exceed` | `FLOAT` | — | `—` | Có | chưa có diễn giải |
| `method` | `VARCHAR(80)` | — | `—` | Không | chưa có diễn giải |
| `confidence` | `VARCHAR(32)` | — | `—` | Không | chưa có diễn giải |
| `details` | `JSON` | — | `<function dict at 0x00000271FDFEAE80>` | Không | chưa có diễn giải |
| `created_at` | `DATETIME` | — | `<function utc_now at 0x00000271FDFEB1A0>` | Không | chưa có diễn giải |

## `transaction_revision`

| Tên | Kiểu | Ràng buộc | Mặc định | NULL | Diễn giải |
|---|---|---|---|---|---|
| `id` | `INTEGER` | PK | `—` | Không | BR07: immutable later value or soft-delete event. |
| `transaction_id` | `INTEGER` | FK → transaction.id | `—` | Không | chưa có diễn giải |
| `version` | `INTEGER` | CHECK ck_revision_version | `—` | Không | chưa có diễn giải |
| `txn_date` | `DATE` | — | `—` | Không | chưa có diễn giải |
| `entered_at` | `DATETIME` | — | `—` | Không | chưa có diễn giải |
| `amount_vnd` | `INTEGER` | CHECK ck_revision_amount | `—` | Không | chưa có diễn giải |
| `kind` | `VARCHAR(16)` | CHECK ck_revision_kind | `expense` | Không | chưa có diễn giải |
| `category_id` | `INTEGER` | FK → category.id | `—` | Có | chưa có diễn giải |
| `is_deleted` | `BOOLEAN` | — | `False` | Không | chưa có diễn giải |
| `reason` | `VARCHAR(500)` | — | `—` | Không | chưa có diễn giải |

## `alert`

| Tên | Kiểu | Ràng buộc | Mặc định | NULL | Diễn giải |
|---|---|---|---|---|---|
| `id` | `INTEGER` | PK | `—` | Không | BR04, BR12, BR13: frozen alert and referenced limit version. |
| `period_id` | `INTEGER` | FK → budget_period.id | `—` | Không | chưa có diễn giải |
| `forecast_id` | `INTEGER` | FK → forecast.id | `—` | Không | chưa có diễn giải |
| `budget_limit_id` | `INTEGER` | FK → budget_limit.id | `—` | Không | chưa có diễn giải |
| `status` | `VARCHAR(16)` | — | `open` | Không | chưa có diễn giải |
| `issued_on` | `DATE` | — | `—` | Không | chưa có diễn giải |
| `forecast_vnd` | `INTEGER` | CHECK ck_alert_amount | `—` | Không | chưa có diễn giải |
| `limit_vnd` | `INTEGER` | CHECK ck_alert_amount | `—` | Không | chưa có diễn giải |
| `p_exceed` | `FLOAT` | — | `—` | Có | chưa có diễn giải |
| `details` | `JSON` | — | `<function dict at 0x00000271FE0185E0>` | Không | chưa có diễn giải |

## `decision`

| Tên | Kiểu | Ràng buộc | Mặc định | NULL | Diễn giải |
|---|---|---|---|---|---|
| `id` | `INTEGER` | PK | `—` | Không | BR14, BR15: immutable user response to an alert. |
| `alert_id` | `INTEGER` | INDEX, FK → alert.id | `—` | Không | chưa có diễn giải |
| `choice` | `VARCHAR(16)` | — | `—` | Không | chưa có diễn giải |
| `action` | `VARCHAR(32)` | — | `—` | Không | chưa có diễn giải |
| `reason` | `VARCHAR(500)` | — | `—` | Có | chưa có diễn giải |
| `new_limit_id` | `INTEGER` | FK → budget_limit.id | `—` | Có | chưa có diễn giải |
| `created_at` | `DATETIME` | — | `<function utc_now at 0x00000271FE05A020>` | Không | chưa có diễn giải |

## Trigger chỉ-thêm-dòng

| Tên | Bảng | Thao tác bị chặn |
|---|---|---|
| `forbid_budget_limit_delete` | `budget_limit` | DELETE |
| `forbid_budget_limit_update` | `budget_limit` | UPDATE |
| `forbid_decision_delete` | `decision` | DELETE |
| `forbid_decision_update` | `decision` | UPDATE |
| `forbid_transaction_revision_delete` | `transaction_revision` | DELETE |
| `forbid_transaction_revision_update` | `transaction_revision` | UPDATE |
