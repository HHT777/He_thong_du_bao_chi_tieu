# Kiểm kê mã nguồn cho mô hình lớp

Sinh tự động từ AST; mô tả và mã BR được lấy nguyên từ docstring. Mục thiếu docstring ghi rõ `không có mô tả`.

Tổng: 40 lớp/model/dataclass; 197 hàm/phương thức; 15 hàm không có docstring.

| Loại | Tên | Tệp | Mô tả | BR trong docstring |
|---|---|---|---|---|

## db/models

| model | `Alert` | `app/db/models.py` | BR04, BR12, BR13: frozen alert and referenced limit version. | BR04, BR12, BR13 |
| model | `BudgetLimit` | `app/db/models.py` | BR03: immutable total or category limit version. | BR03 |
| model | `BudgetPeriod` | `app/db/models.py` | BR01: one calendar month per user. | BR01 |
| model | `Category` | `app/db/models.py` | BR02: optional user-owned expense category. | BR02 |
| model | `Decision` | `app/db/models.py` | BR14, BR15: immutable user response to an alert. | BR14, BR15 |
| model | `Forecast` | `app/db/models.py` | BR09, BR10: checkpoint result tied to a limit version. | BR09, BR10 |
| model | `PeriodReconciliation` | `app/db/models.py` | BR17, BR18: frozen close result with both exceed definitions. | BR17, BR18 |
| model | `TransactionRecord` | `app/db/models.py` | BR05, BR06: original transaction and separately stored entry time. | BR05, BR06 |
| model | `TransactionRevision` | `app/db/models.py` | BR07: immutable later value or soft-delete event. | BR07 |
| model | `User` | `app/db/models.py` | BR19: owner of periods and categories. | BR19 |
| function | `utc_now` | `app/db/models.py` | Return a timezone aware timestamp for new rows. | — |

## domain

| dataclass | `AlertState` | `app/domain/alerts.py` | BR04, BR13: minimal frozen alert state used for reissue decisions. | BR04, BR13 |
| function | `alert_content` | `app/domain/alerts.py` | BR04, BR12: freeze all facts shown when an alert is issued. | BR04, BR12 |
| function | `can_issue_alert` | `app/domain/alerts.py` | BR11, BR13: allow at most one open alert and constrained reissue. | BR11, BR13 |
| function | `threshold_reached` | `app/domain/alerts.py` | BR11: apply configured theta or probability policy. | BR11 |
| function | `validate_decision` | `app/domain/alerts.py` | BR14, BR15: validate a decision without removing its alert. | BR14, BR15 |
| dataclass | `ForecastResult` | `app/domain/forecasting.py` | BR09, BR10: integer-money forecast with explicit confidence. | BR09, BR10 |
| function | `checkpoint_features` | `app/domain/forecasting.py` | BR06, BR09: build active-model features from transactions visible at day d. | BR06, BR09 |
| function | `fallback_forecast` | `app/domain/forecasting.py` | BR10: extrapolate to the actual n days in this calendar month. | BR10 |
| function | `forecast_at` | `app/domain/forecasting.py` | BR06, BR09, BR10: use only day-d data and fall back when history is short. | BR06, BR09, BR10 |
| dataclass | `AlertSnapshot` | `app/domain/reconciliation.py` | BR04, BR18: alert keeps the limit used when it was issued. | BR04, BR18 |
| dataclass | `ForecastSnapshot` | `app/domain/reconciliation.py` | BR17: forecast value to compare with the final total. | BR17 |
| function | `first_cross_day` | `app/domain/reconciliation.py` | BR17, BR18: find the first transaction day with cumulative expense > limit. | BR17, BR18 |
| function | `reconcile_period` | `app/domain/reconciliation.py` | BR04, BR15, BR17, BR18: report both exceed rules and classify alerts. | BR04, BR15, BR17, BR18 |
| dataclass | `LedgerVersion` | `app/domain/rules.py` | BR06, BR07: one as-entered version of a transaction. | BR06, BR07 |
| dataclass | `LimitVersion` | `app/domain/rules.py` | BR03: one immutable limit version. | BR03 |
| function | `as_of_entries` | `app/domain/rules.py` | BR06, BR07: use the latest entered version visible on day d, then txn_date ≤ d. | BR06, BR07 |
| function | `category_limit_warnings` | `app/domain/rules.py` | BR02: warn without blocking when category limits exceed the total. | BR02 |
| function | `cumulative_vnd` | `app/domain/rules.py` | BR06, BR07: sum visible expense versions by day d. | BR06, BR07 |
| function | `current_limit` | `app/domain/rules.py` | BR03: return the last total-limit version effective at a timestamp. | BR03 |
| function | `duplicate_ids` | `app/domain/rules.py` | BR08: identify suspected duplicates without silently removing them. | BR08 |
| function | `month_bounds` | `app/domain/rules.py` | BR01: define a budget period by one calendar month. | BR01 |
| function | `next_limit_version` | `app/domain/rules.py` | BR03: create a new limit version without changing any prior version. | BR03 |
| function | `next_transaction_revision` | `app/domain/rules.py` | BR07, BR17: append a version instead of changing or deleting the old row. | BR07, BR17 |
| function | `positive_vnd` | `app/domain/rules.py` | BR02, BR05: accept only positive integer đồng. | BR02, BR05 |
| function | `review_reasons` | `app/domain/rules.py` | BR16: suggest review for an outlier; never reject the transaction. | BR16 |
| function | `validate_revision` | `app/domain/rules.py` | BR07, BR17: revisions are new records; closed periods need a reason. | BR07, BR17 |
| function | `validate_transaction` | `app/domain/rules.py` | BR05, BR06: validate money, calendar date, and actual entry time. | BR05, BR06 |

## services

| function | `decide_alert` | `app/services/alert_service.py` | BR14, BR15, BR19: append a decision; adjustment appends a new limit version. | BR14, BR15, BR19 |
| function | `list_alerts` | `app/services/alert_service.py` | BR13, BR19: list alerts only through owned periods. | BR13, BR19 |
| function | `maybe_issue_alert` | `app/services/alert_service.py` | BR04, BR11, BR12, BR13: issue one alert with immutable forecast and limit facts. | BR04, BR11, BR12, BR13 |
| function | `serialize_alert` | `app/services/alert_service.py` | BR04, BR12: return frozen alert content and its current status. | BR04, BR12 |
| function | `period_audit` | `app/services/audit_service.py` | BR03, BR07, BR14, BR19: combine immutable events for UC10. | BR03, BR07, BR14, BR19 |
| function | `login` | `app/services/auth_service.py` | BR19: verify credentials without revealing which field was wrong. | BR19 |
| function | `login_limited` | `app/services/auth_service.py` | BR19: reserve a login attempt and clear its IP window after success. | BR19 |
| function | `me` | `app/services/auth_service.py` | BR19: expose only public fields for the authenticated owner. | BR19 |
| function | `register` | `app/services/auth_service.py` | BR19: persist only an Argon2id hash for a new owner. | BR19 |
| function | `archive_category` | `app/services/category_service.py` | BR02, BR19: archive rather than delete a referenced category. | BR02, BR19 |
| function | `create_category` | `app/services/category_service.py` | BR02, BR19: create a user-owned category. | BR02, BR19 |
| function | `list_categories` | `app/services/category_service.py` | BR02, BR19: list only the owner's categories. | BR02, BR19 |
| function | `rename_category` | `app/services/category_service.py` | BR02, BR19: rename an owned category. | BR02, BR19 |
| function | `serialize_category` | `app/services/category_service.py` | BR02, BR19: expose only nonsecret category fields. | BR02, BR19 |
| function | `close_period` | `app/services/close_service.py` | BR15, BR17, BR18, BR19: close only an owned month after its last day. | BR15, BR17, BR18, BR19 |
| function | `get_reconciliation` | `app/services/close_service.py` | BR17, BR19: expose a close result only after owner validation. | BR17, BR19 |
| function | `serialize_reconciliation` | `app/services/close_service.py` | BR17, BR18: expose both exceed definitions and detailed comparisons. | BR17, BR18 |
| function | `end_of_day` | `app/services/common.py` | BR06: include all entries through the selected calendar day. | BR06 |
| function | `entry_time` | `app/services/common.py` | BR06: stamp demo entries on simulated day and real entries in UTC. | BR06 |
| function | `ledger_versions` | `app/services/common.py` | BR06, BR07, BR19: reconstruct all versions in one already-owned period. | BR06, BR07, BR19 |
| function | `owned_alert` | `app/services/common.py` | BR19: join to the owner before exposing an alert. | BR19 |
| function | `owned_category` | `app/services/common.py` | BR19: reject cross-user category access with 404. | BR19 |
| function | `owned_forecast` | `app/services/common.py` | BR19: join to the owner before exposing a forecast. | BR19 |
| function | `owned_period` | `app/services/common.py` | BR19: return only a period belonging to the authenticated user. | BR19 |
| function | `owned_transaction` | `app/services/common.py` | BR19: join to the owner before exposing a transaction. | BR19 |
| function | `total_limit_on` | `app/services/common.py` | BR02, BR03, BR19: use only an effective total-limit version. | BR02, BR03, BR19 |
| function | `utc` | `app/services/common.py` | BR06: normalize SQLite's naive timestamps to UTC for as-of comparisons. | BR06 |
| function | `advance_demo` | `app/services/demo_service.py` | BR09, BR19: advance a demo clock and run every checkpoint crossed. | BR09, BR19 |
| function | `demo_data_fingerprint` | `app/services/demo_service.py` | Hash canonical demo rows without account IDs, tokens or password hashes. | — |
| function | `reset_demo` | `app/services/demo_service.py` | BR19: create a fresh isolated copy of this owner's fixed demo data. | BR19 |
| function | `seed_demo` | `app/services/demo_service.py` | BR01, BR05, BR06: seed one isolated user with six simulated history months. | BR01, BR05, BR06 |
| function | `shifted_month` | `app/services/demo_service.py` | BR01: move across calendar months without assuming a fixed month length. | BR01 |
| function | `active_metadata` | `app/services/forecast_service.py` | BR10, BR12: read model limitations and calibration provenance. | BR10, BR12 |
| function | `history_totals` | `app/services/forecast_service.py` | BR06, BR10, BR19: sum owner-only earlier months visible by forecast day. | BR06, BR10, BR19 |
| function | `list_forecasts` | `app/services/forecast_service.py` | BR09, BR19: list only forecasts in an owned period. | BR09, BR19 |
| function | `run_forecast` | `app/services/forecast_service.py` | BR06, BR09, BR10, BR11, BR19: reuse as-of features and persist one snapshot. | BR06, BR09, BR10, BR11, BR19 |
| function | `serialize_forecast` | `app/services/forecast_service.py` | BR09, BR12: return integer-money predictions and limitations. | BR09, BR12 |
| function | `lab_model` | `app/services/lab_service.py` | Return selected model metadata without its large calibration residual arrays. | — |
| function | `lab_results` | `app/services/lab_service.py` | Return curated figures copied directly from committed research JSONs. | — |
| function | `add_limit` | `app/services/limit_service.py` | BR02, BR03, BR19: append a limit and warn when category totals exceed total. | BR02, BR03, BR19 |
| function | `list_limits` | `app/services/limit_service.py` | BR03, BR19: list all versions after validating period ownership. | BR03, BR19 |
| function | `serialize_limit` | `app/services/limit_service.py` | BR03: expose a frozen limit version. | BR03 |
| function | `create_period` | `app/services/period_service.py` | BR01, BR19: create a unique owner-month pair. | BR01, BR19 |
| function | `list_periods` | `app/services/period_service.py` | BR01, BR19: list only periods owned by this user. | BR01, BR19 |
| function | `overview` | `app/services/period_service.py` | BR01, BR06, BR19: show owner-only cumulative spending as of the clock. | BR01, BR06, BR19 |
| function | `serialize_period` | `app/services/period_service.py` | BR01: expose one user's calendar period. | BR01 |
| function | `create_transaction` | `app/services/tx_service.py` | BR05, BR06, BR08, BR16, BR19: validate and insert an owned transaction. | BR05, BR06, BR08, BR16, BR19 |
| function | `list_review` | `app/services/tx_service.py` | BR16, BR19: list only pending review items in an owned period. | BR16, BR19 |
| function | `list_transactions` | `app/services/tx_service.py` | BR06, BR07, BR19: show latest nondeleted versions in an owned period. | BR06, BR07, BR19 |
| function | `mark_reviewed` | `app/services/tx_service.py` | BR16, BR19: mark a suggestion reviewed without removing the transaction. | BR16, BR19 |
| function | `revise_transaction` | `app/services/tx_service.py` | BR07, BR17, BR19: append one correction or soft-delete; require closed-period reason. | BR07, BR17, BR19 |
| function | `serialize_transaction` | `app/services/tx_service.py` | BR05, BR06: expose original transaction fields without hidden data. | BR05, BR06 |

## routers

| function | `decide` | `app/routers/alerts.py` | BR14, BR15, BR19: append an alert decision. | BR14, BR15, BR19 |
| function | `list_all` | `app/routers/alerts.py` | BR13, BR19: list owner-visible alerts. | BR13, BR19 |
| function | `audit` | `app/routers/audit.py` | BR03, BR07, BR14, BR19: show immutable owner-only events. | BR03, BR07, BR14, BR19 |
| function | `login` | `app/routers/auth.py` | BR19: authenticate without disclosing which credential was wrong. | BR19 |
| function | `me` | `app/routers/auth.py` | BR19: return the authenticated user's own public fields. | BR19 |
| function | `register` | `app/routers/auth.py` | BR19: register a password hash and issue an expiring token. | BR19 |
| function | `archive` | `app/routers/categories.py` | BR02, BR19: archive rather than delete a category. | BR02, BR19 |
| function | `create` | `app/routers/categories.py` | BR02, BR19: create a category. | BR02, BR19 |
| function | `list_all` | `app/routers/categories.py` | BR02, BR19: list owned categories. | BR02, BR19 |
| function | `rename` | `app/routers/categories.py` | BR02, BR19: rename an owned category. | BR02, BR19 |
| function | `close` | `app/routers/close.py` | BR17, BR18, BR19: close one owned period. | BR17, BR18, BR19 |
| function | `reconciliation` | `app/routers/close.py` | BR17, BR19: get one owned close report. | BR17, BR19 |
| function | `advance` | `app/routers/demo.py` | BR09, BR19: step a demo month through all crossed marks. | BR09, BR19 |
| function | `reset` | `app/routers/demo.py` | BR19: restore a fresh demo data copy for an authenticated demo owner. | BR19 |
| function | `seed` | `app/routers/demo.py` | Create an isolated demo owner and six history months. | — |
| function | `list_all` | `app/routers/forecasts.py` | BR09, BR19: list forecasts for one owned period. | BR09, BR19 |
| function | `run` | `app/routers/forecasts.py` | BR06, BR09, BR19: run or fetch the same forecast snapshot. | BR06, BR09, BR19 |
| function | `health` | `app/routers/health.py` | Return a simple process health signal. | — |
| function | `model` | `app/routers/lab.py` | Return active model metadata without raw residual arrays. | — |
| function | `results` | `app/routers/lab.py` | Return curated result metadata from JSON artifacts. | — |
| function | `add` | `app/routers/limits.py` | BR02, BR03, BR19: append one owned limit version. | BR02, BR03, BR19 |
| function | `list_all` | `app/routers/limits.py` | BR03, BR19: list immutable versions for one owned period. | BR03, BR19 |
| function | `create` | `app/routers/periods.py` | BR01, BR19: create an owned month. | BR01, BR19 |
| function | `list_all` | `app/routers/periods.py` | BR01, BR19: list only owned months. | BR01, BR19 |
| function | `overview` | `app/routers/periods.py` | BR06, BR19: show an owner-only period overview. | BR06, BR19 |
| function | `create` | `app/routers/transactions.py` | BR05, BR06, BR08, BR16, BR19: create an owned transaction. | BR05, BR06, BR08, BR16, BR19 |
| function | `list_all` | `app/routers/transactions.py` | BR06, BR07, BR19: list the current owned transaction versions. | BR06, BR07, BR19 |
| function | `remove` | `app/routers/transactions.py` | BR07, BR17, BR19: append a soft-delete version. | BR07, BR17, BR19 |
| function | `review` | `app/routers/transactions.py` | BR16, BR19: show suggestions for one owned period. | BR16, BR19 |
| function | `reviewed` | `app/routers/transactions.py` | BR16, BR19: mark a suggestion reviewed. | BR16, BR19 |
| function | `revise` | `app/routers/transactions.py` | BR07, BR17, BR19: append a correction version. | BR07, BR17, BR19 |

## schemas

| class | `AdvanceInput` | `app/schemas/api.py` | không có mô tả | — |
| class | `CategoryInput` | `app/schemas/api.py` | không có mô tả | — |
| class | `DecisionInput` | `app/schemas/api.py` | không có mô tả | — |
| class | `DeleteInput` | `app/schemas/api.py` | không có mô tả | — |
| class | `DemoSeedInput` | `app/schemas/api.py` | Optional credentials supplied only when demo mode is enabled. | — |
| class | `EmailInput` | `app/schemas/api.py` | không có mô tả | — |
| class | `ForecastInput` | `app/schemas/api.py` | không có mô tả | — |
| class | `LimitInput` | `app/schemas/api.py` | không có mô tả | — |
| class | `LoginInput` | `app/schemas/api.py` | không có mô tả | — |
| class | `PeriodInput` | `app/schemas/api.py` | không có mô tả | — |
| class | `RegisterInput` | `app/schemas/api.py` | không có mô tả | — |
| class | `TransactionInput` | `app/schemas/api.py` | không có mô tả | — |
| class | `TransactionPatch` | `app/schemas/api.py` | không có mô tả | — |
| function | `validate_email` | `app/schemas/api.py` | BR19: reject obviously malformed login identifiers without optional packages. | BR19 |

## ngansach — lõi khoa học

| function | `compare` | `src/ngansach/cli.py` | Compare a reproduced value with its immutable source expectation. | — |
| function | `compare_published` | `src/ngansach/cli.py` | Match a source table exactly at its stated number of decimal places. | — |
| function | `diagnosis_proof` | `src/ngansach/cli.py` | Check that D1 proves port/notebook parity under the locked decision rule. | — |
| function | `git_sha` | `src/ngansach/cli.py` | Read the exact source revision when available. | — |
| function | `library_versions` | `src/ngansach/cli.py` | Record the installed versions that produced the result. | — |
| function | `main` | `src/ngansach/cli.py` | Run the reproduce subcommand and print every differing golden value. | — |
| function | `reproduce` | `src/ngansach/cli.py` | Run the P1 experiment without changing the simulation or model choices. | — |
| function | `safe_number` | `src/ngansach/cli.py` | Convert nonfinite statistics to JSON null. | — |
| dataclass | `SimConfig` | `src/ngansach/config.py` | không có mô tả | — |
| function | `config_hash` | `src/ngansach/config.py` | Hash the complete simulation configuration. | — |
| function | `to_dict` | `src/ngansach/config.py` | Return a JSON-compatible configuration record. | — |
| function | `_parse_date` | `src/ngansach/data/berka.py` | Parse original YYMMDD or exported ISO dates without locale inference. | — |
| function | `calendar_year_split` | `src/ngansach/data/berka.py` | Choose early full calendar years for train, penultimate for val, last for test. | — |
| function | `load_transactions` | `src/ngansach/data/berka.py` | Read CTU CSV or original semicolon ASC with explicit date and text parsing. | — |
| function | `monthly_outflow_table` | `src/ngansach/data/berka.py` | BR06: retain all calendar months and count only explicitly observed debit types. | BR06 |
| function | `source_profile` | `src/ngansach/data/berka.py` | Describe observed columns, debit candidates, operations, and rows by year. | — |
| function | `training_floor` | `src/ngansach/data/berka.py` | Select the tenth percentile using only rows in calendar training years. | — |
| function | `with_proxy_budget` | `src/ngansach/data/berka.py` | BR06: derive each month's proxy budget solely from previous months. | BR06 |
| function | `evaluate_alerts` | `src/ngansach/evaluation/alerts.py` | BR11: count timely hits, false alarms, misses, and assumed cost. | BR11 |
| function | `tune_theta` | `src/ngansach/evaluation/alerts.py` | BR11: choose the first minimum on the notebook's validation grid. | BR11 |
| function | `bootstrap_diff_by_household` | `src/ngansach/evaluation/metrics.py` | Resample households and compute notebook WAPE-difference intervals. | — |
| function | `mae` | `src/ngansach/evaluation/metrics.py` | Return mean absolute error in VND. | — |
| function | `wape` | `src/ngansach/evaluation/metrics.py` | Return weighted absolute percentage error. | — |
| function | `_interval` | `src/ngansach/evaluation/paired.py` | không có mô tả | — |
| function | `_period_loss` | `src/ngansach/evaluation/paired.py` | không có mô tả | — |
| function | `paired_cost` | `src/ngansach/evaluation/paired.py` | Bootstrap alert cost(method) minus cost(baseline) by whole household. | — |
| function | `paired_wape` | `src/ngansach/evaluation/paired.py` | Bootstrap WAPE(method) minus WAPE(baseline) by whole household. | — |
| function | `compare_policies` | `src/ngansach/evaluation/policy.py` | BR11: tune theta and p* on validation, compare paired costs on test. | BR11 |
| function | `paired_household_components` | `src/ngansach/evaluation/policy.py` | BR11: retain whole-household loss numerators for repeatable paired bootstrap. | BR11 |
| function | `paired_interval` | `src/ngansach/evaluation/policy.py` | Bootstrap paired cost by resampling whole households with a fixed seed. | — |
| function | `period_losses` | `src/ngansach/evaluation/policy.py` | BR11: return the exact notebook loss for every period. | BR11 |
| function | `residual_policy` | `src/ngansach/evaluation/policy.py` | BR06, BR11: derive probabilities and intervals from validation residuals only. | BR06, BR11 |
| function | `stratified_seed_interval` | `src/ngansach/evaluation/policy.py` | Bootstrap households inside each seed, then average each sampled grid cell. | — |
| function | `alert_arrays` | `src/ngansach/experiment.py` | Sort period checkpoints exactly as the notebook before alert scoring. | — |
| function | `evaluate_rq2` | `src/ngansach/experiment.py` | BR11: tune each threshold on validation, score once on test. | BR11 |
| function | `run_experiment` | `src/ngansach/experiment.py` | Generate and score one explicitly configured simulation run. | — |
| function | `train_and_predict` | `src/ngansach/experiment.py` | BR06, BR09: fit on training months and forecast at fixed checkpoints. | BR06, BR09 |
| function | `build_mark_table` | `src/ngansach/features.py` | BR06, BR09: build features at day d from cumulative amounts no later than d. | BR06, BR09 |
| function | `predict` | `src/ngansach/forecast_service.py` | BR06, BR12: forecast only from verified day-d features and explain LR terms. | BR06, BR12 |
| function | `linear_extrapolation` | `src/ngansach/models/baselines.py` | BR09: extrapolate observed cumulative spending to day 30. | BR09 |
| function | `ratio_forecast` | `src/ngansach/models/baselines.py` | BR09: divide observed spending by the training-period typical ratio. | BR09 |
| function | `typical_ratio` | `src/ngansach/models/baselines.py` | BR10: learn a median cumulative share for each checkpoint from training only. | BR10 |
| class | `ProbabilisticResult` | `src/ngansach/models/probabilistic.py` | không có mô tả | — |
| function | `_empirical_probability` | `src/ngansach/models/probabilistic.py` | không có mô tả | — |
| function | `conformal_quantile` | `src/ngansach/models/probabilistic.py` | Use the finite-sample split-conformal absolute-residual quantile. | — |
| function | `fit_probabilistic` | `src/ngansach/models/probabilistic.py` | BR06, BR11: fit classifiers on train; calibrate only on validation. | BR06, BR11 |
| function | `probability_metrics` | `src/ngansach/models/probabilistic.py` | Return Brier, log loss, ROC-AUC, ECE(10), and reliability bins. | — |
| function | `reliability` | `src/ngansach/models/probabilistic.py` | Return count, mean probability and observed rate for equal-width bins. | — |
| class | `Regressor` | `src/ngansach/models/registry.py` | Only the estimator methods used by the fixed notebook workflow. | — |
| function | `fit` | `src/ngansach/models/registry.py` | không có mô tả | — |
| function | `make_models` | `src/ngansach/models/registry.py` | Construct LR, RF, and XGBoost with the source notebook parameters. | — |
| function | `predict` | `src/ngansach/models/registry.py` | không có mô tả | — |
| function | `export_vietnamese_csv` | `src/ngansach/sim/generator.py` | Export the exact legacy column order with a UTF-8 BOM. | — |
| function | `generate` | `src/ngansach/sim/generator.py` | Return notebook-identical exported-month rows without the daily array. | — |
| function | `generate_with_daily` | `src/ngansach/sim/generator.py` | Generate notebook-identical rows and rounded daily VND for all simulated months. | — |
| dataclass | `ScenarioData` | `src/ngansach/sim/scenarios.py` | không có mô tả | — |
| function | `_move_to_day` | `src/ngansach/sim/scenarios.py` | Move integer 50k VND units without changing the monthly total. | — |
| function | `_rebuild_frame` | `src/ngansach/sim/scenarios.py` | Recompute totals, history and checkpoints after a scenario changes daily cash flow. | — |
| function | `generate_scenario` | `src/ngansach/sim/scenarios.py` | Generate S0–S3 with an independent scenario RNG and explicit assumptions. | — |
| function | `temporal_split` | `src/ngansach/splits.py` | Return month indices 3–15, 16–19, and 20–23 without cross-period leakage. | — |

## app — tầng ứng dụng khác

| function | `current_day` | `app/clock.py` | BR05, BR09: use simulated day only for an enabled demo period. | BR05, BR09 |
| dataclass | `BusinessConfig` | `app/config.py` | BR09, BR11, BR13, BR16, BR18: configurable proposed business thresholds. | BR09, BR11, BR13, BR16, BR18 |
| function | `__post_init__` | `app/config.py` | BR09, BR11, BR13, BR16, BR18: reject invalid business configuration. | BR09, BR11, BR13, BR16, BR18 |
| function | `from_environment` | `app/config.py` | BR09, BR11, BR13, BR16, BR18: load replaceable defaults from environment. | BR09, BR11, BR13, BR16, BR18 |
| class | `Base` | `app/db/base.py` | Base for the ten ERD entities. | — |
| function | `schema_is_current` | `app/db/schema.py` | Require the database revision and core table to match Alembic head. | — |
| function | `enable_foreign_keys` | `app/db/session.py` | không có mô tả | — |
| function | `make_engine` | `app/db/session.py` | BR01, BR19: create an engine that enforces declared SQLite foreign keys. | BR01, BR19 |
| function | `make_session_factory` | `app/db/session.py` | BR19: provide short-lived sessions for owner-filtered services in Stage B. | BR19 |
| function | `get_session` | `app/deps.py` | BR19: provide a request-scoped database session. | BR19 |
| function | `get_user_id` | `app/deps.py` | BR19: authenticate a current user before any private query. | BR19 |
| class | `ApiError` | `app/errors.py` | Represent a safe public API failure. | — |
| function | `__init__` | `app/errors.py` | không có mô tả | — |
| function | `api_error_handler` | `app/errors.py` | Return a stable code and Vietnamese message. | — |
| function | `database_error_handler` | `app/errors.py` | Log only the error class so SQL parameters and submitted values stay private. | — |
| function | `integrity_error_handler` | `app/errors.py` | Translate database constraints without exposing SQL or a stack trace. | — |
| function | `validation_error_handler` | `app/errors.py` | Hide framework validation internals from clients. | — |
| function | `value_error_handler` | `app/errors.py` | Translate rejected business inputs without exposing a traceback. | — |
| class | `FrontendStaticFiles` | `app/main.py` | Keep unknown API paths out of the frontend static mount. | — |
| class | `SchemaCheckedApp` | `app/main.py` | Fail ASGI startup cleanly when the real database lacks migrations. | — |
| function | `__call__` | `app/main.py` | không có mô tả | — |
| function | `_developer_docs_html` | `app/main.py` | Render the dev API index without inline script, style, or external assets. | — |
| function | `create_app` | `app/main.py` | Create one API with injected DB, clock, and predictor for isolated tests. | — |
| function | `developer_docs` | `app/main.py` | Serve a CSP-safe development API index. | — |
| function | `developer_redoc` | `app/main.py` | Keep the old development URL pointing to the API index. | — |
| function | `get_response` | `app/main.py` | không có mô tả | — |
| function | `secure_send` | `app/main.py` | không có mô tả | — |
| class | `BodySizeLimitMiddleware` | `app/security.py` | Reject oversized HTTP requests before their body reaches API handlers. | — |
| class | `LoginRateLimiter` | `app/security.py` | Reserve failed-login slots per connection IP in one process. | — |
| function | `__call__` | `app/security.py` | không có mô tả | — |
| function | `__init__` | `app/security.py` | không có mô tả | — |
| function | `__init__` | `app/security.py` | không có mô tả | — |
| function | `_reject` | `app/security.py` | không có mô tả | — |
| function | `attempt` | `app/security.py` | BR19: block the sixth unfinished login attempt in one window. | BR19 |
| function | `cors_origins` | `app/security.py` | Accept only explicit HTTP(S) origins for CORS. | — |
| function | `hash_password` | `app/security.py` | BR19: hash a password with Argon2id before persistence. | BR19 |
| function | `issue_token` | `app/security.py` | BR19: issue an expiring access token for one owner. | BR19 |
| function | `jwt_secret_from_dotenv` | `app/security.py` | Read only JWT_SECRET from a local .env without exposing other values. | — |
| function | `replay` | `app/security.py` | không có mô tả | — |
| function | `success` | `app/security.py` | BR19: clear reservations after a valid login. | BR19 |
| function | `token_user_id` | `app/security.py` | BR19: require a valid signature, expiry, issuer, and owner id. | BR19 |
| function | `verify_password` | `app/security.py` | BR19: reject mismatches without revealing stored material. | BR19 |
