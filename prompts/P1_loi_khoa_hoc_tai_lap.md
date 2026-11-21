# P1 — Lõi khoa học: chuyển notebook thành package có test, tái lập đúng số liệu cũ

**Mục tiêu:** chuyển logic trong `legacy/thuc_nghiem_du_bao_ngan_sach.ipynb` thành package `src/ngansach/` sạch, có kiểm thử, và **tái lập đúng** kết quả hiện có trước khi cải tiến bất cứ điều gì (P2). Nguồn chân lý = notebook (bản XGBoost), không phải `thuc_nghiem.py`.

## Đọc trước
`AGENTS.md`; notebook (các ô: cấu hình, `sinh_du_lieu`, `bang_theo_moc`, `chia_tap`, `huan_luyen`, `canh_bao`, `danh_gia_rq2`, bootstrap); `docs/rules/BR.md` (BR06, BR09, BR10, BR11).

## Việc cần làm
**Cấu trúc package**
```
src/ngansach/
  config.py            # SimConfig (frozen dataclass): seed=20261116, n_households=200, n_months=24, sigma=0.12,
                       # marks=(10,15,20,25), round_day=50_000, round_limit=100_000; to_dict(), config_hash()
  sim/generator.py     # generate(cfg)->DataFrame ; generate_with_daily(cfg)->(DataFrame, daily_amounts)
  features.py          # build_mark_table(df, marks, normalize_by="limit"); FEATURES; (normalize_by="avg3" để P2 dùng)
  splits.py            # temporal_split(T): train tháng idx 3-15, val 16-19, test 20-23
  models/baselines.py  # linear_extrapolation, typical_ratio(median trên train)
  models/registry.py   # make_models(seed): LinearRegression, RandomForest(300, min_samples_leaf=5), XGBRegressor(500, depth 4, lr .05, subsample .8, hist)
  evaluation/metrics.py     # wape, mae, bootstrap_diff_by_household(B=1000, seed=1)
  evaluation/alerts.py      # evaluate_alerts(F, L, cross_day, theta, k), tune_theta(grid 0.80..1.20 step 0.01)
  cli.py               # python -m ngansach.cli reproduce
experiments/reproduce_legacy.py
```
**Quy tắc port**
1. Port bộ sinh dữ liệu **nguyên văn thứ tự gọi RNG** (`np.random.default_rng(seed)`, cùng thứ tự `lognormal`, `uniform`, `normal`, `random`, `integers`). Đổi tên biến sang tiếng Anh nhưng không đổi dòng chảy ngẫu nhiên. `generate_with_daily` trả thêm mảng chi tiêu theo ngày (200×24×30, **sau** làm tròn) cho dữ liệu demo ở P4; `generate` phải cho kết quả y hệt cũ.
2. Giữ ánh xạ cột sang tên tiếng Việt và hàm `export_vietnamese_csv()` xuất **UTF-8-BOM** giống file cũ.
3. Chuẩn hóa đặc trưng và mục tiêu theo hạn mức đúng như notebook (7 đặc trưng; mục tiêu `tong_chi/han_muc`). Tham số `normalize_by` mặc định `"limit"`, chưa dùng `"avg3"` ở phiên này.
4. `evaluate_alerts` giữ nguyên định nghĩa: **bắt đúng** = kỳ vượt và có cảnh báo ở mốc **trước** ngày vượt đầu tiên; **báo sai** = kỳ không vượt mà có cảnh báo; **bỏ sót** = kỳ vượt không bắt đúng; chi phí = (báo sai + k·bỏ sót)/số kỳ; mốc tham chiếu "không bao giờ" và "luôn cảnh báo ở ngày 10".

**Số liệu vàng** — tạo `tests/golden/legacy_expected.json` từ bảng sau (tập kiểm tra, seed 20261116, σ=0,12):
- Dữ liệu: shape (4200, 17); tỷ lệ vượt 0,356; số kỳ-hộ train/val/test = 2600/800/800; test có 276 kỳ vượt (524 không vượt).
- WAPE % ngày 10/15/20/25: LR 9,1/7,4/5,5/3,3 · RF 9,3/7,7/5,6/3,6 · XGB 9,3/7,6/5,8/3,9 · ngoại suy tuyến tính 15,3/10,9/7,4/3,8 · tỷ lệ lũy kế 12,1/8,6/5,8/3,5.
- Chi phí k=2/3/5: LR 0,174/0,215/0,290 · RF 0,178/0,224/0,286 · XGB 0,185/0,230/0,284 · ngoại suy 0,244/0,281/0,342 · tỷ lệ 0,201/0,230/0,281 · không bao giờ 0,690/1,035/1,725 · luôn cảnh báo 0,655/0,655/0,655.
- k=3: θ chọn LR 1,01 / RF 1,03 / XGB 1,00; số kỳ báo sai 82/59/124; bỏ sót 30/40/20.
- Độ nhạy 5 seed (100–104), σ=0,12, trung bình: WAPE ngày 20 LR 0,053, RF 0,054, XGB 0,054; chi phí k=3 LR 0,208, RF 0,231, XGB 0,216.

**Dung sai & kỷ luật:** dữ liệu mô phỏng phải **trùng khít** (so với `legacy/du_lieu_mo_phong_tieng_viet.csv`); LR: sai lệch tuyệt đối WAPE ≤ 0,0005; RF/XGB: WAPE ≤ 0,002, chi phí ≤ 0,01 (khác phiên bản thư viện). **Nếu vượt dung sai: DỪNG, in bảng chênh lệch, ghi `docs/decisions/` — tuyệt đối không chỉnh tham số cho "khớp".**

**Test bắt buộc**
- `test_generator_matches_legacy_csv`; `test_split_sizes`; `test_alert_counts_never_always`.
- **Không rò rỉ (BR06):** với mọi mốc d, đổi ngẫu nhiên các cột `luy_ke_{>d}` và `tong_chi` rồi tính lại đặc trưng ⇒ đặc trưng tại mốc d không đổi.
- Kiểm tra đơn điệu: lũy kế không giảm; `cross_day` nhất quán với lũy kế và hạn mức.
- `tests/test_parity_notebook.py` (đánh dấu `slow`): exec các ô code của notebook trong namespace riêng, so DataFrame kết quả với package.
- Thuộc tính (hypothesis): WAPE ≥ 0; chi phí "luôn cảnh báo" = tỷ lệ kỳ không vượt.

`python -m ngansach.cli reproduce` ghi `artifacts/results/reproduction.json` (kết quả, so với golden, trạng thái PASS/FAIL, seed, phiên bản thư viện, git SHA) và in bảng so sánh.

## Tiêu chí hoàn thành
- [ ] `make check` xanh; `pytest -m slow` xanh (hoặc nêu rõ lý do không chạy được).
- [ ] `reproduce` cho PASS toàn bộ mục golden, hoặc có báo cáo chênh lệch chi tiết nếu không.
- [ ] CSV tái sinh trùng khít file legacy.
- [ ] Không có số liệu mới nào ngoài số liệu vàng.

## Không được làm
Không đổi tham số mô hình, lưới θ, cách chia tập, seed. Không thêm đặc trưng. Không dùng `thuc_nghiem.py` làm chuẩn.
