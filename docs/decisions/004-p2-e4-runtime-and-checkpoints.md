# 004 — Thời gian và checkpoint lưới E4

## Bối cảnh

E4 đầy đủ có 20 seed (200–219) × 3 mức σ × 4 kịch bản = 240 ô. Windows sandbox không cho joblib tạo worker song song; mô hình dùng `n_jobs=1`. Người dùng yêu cầu đo một ô và chỉ chạy bản `--quick` trong sandbox, không rút gọn lưới đầy đủ.

## Số đo và ước lượng

Đo bằng `experiments/e4_robustness.py --seed 200 --sigma 0.12 --scenario S0`: 15,07 giây; S1 cùng seed/σ là 15,43 giây. Hai số đo ban đầu được giữ ở [`e4_runtime_benchmark.json`](../../artifacts/results/e4_runtime_benchmark.json) vì các checkpoint được chạy lại sau khi commit mã. Mỗi ô gồm sinh dữ liệu, huấn luyện LR/RF/XGB, chấm chi phí k=3 và bootstrap theo hộ 1.000 lần. Lấy trung bình hai số đo 15,25 giây/ô, 240 ô cần khoảng 3.660 giây ≈ 61 phút tuần tự. Đây là **ước lượng**, không phải thời gian đo của toàn lưới; máy nhiều tiến trình có thể nhanh hơn hoặc chậm hơn do tranh CPU/RAM. Bản `--quick` có 3 seed × 3 σ × 2 kịch bản = 18 ô, ước khoảng 4,6 phút tuần tự.

## Lựa chọn

Mỗi ô ghi `artifacts/results/e4_cells/{scenario}_seed{seed}_sigma{sigma}.json` bằng ghi tạm rồi `os.replace`. Chạy lại sẽ bỏ qua ô có `status=COMPLETE` và `config_hash` khớp. Một tiến trình chỉ xử lý một ô qua `--seed`, `--sigma`, `--scenario`; có thể gọi nhiều tiến trình PowerShell ngoài sandbox bằng `powershell -File scripts/run_e4_parallel.ps1 -MaxWorkers 2`, đổi số tiến trình theo RAM. Script ghi log riêng mỗi ô và gọi `--aggregate --full` khi mọi ô thành công. `--aggregate --full` chỉ tổng hợp khi đủ cả 240 ô; thiếu ô trả `INCOMPLETE` và danh sách còn thiếu. `--quick` dùng đúng ba seed 200–202, đủ ba σ, S0–S1. Không dùng kết quả quick để chọn mô hình sản phẩm theo E5.

## Cách đảo ngược

Chạy lại ô cần thay thế sau khi đổi cấu hình/schema; checkpoint cũ không được nhận nếu hash khác. Sau khi đổi **mã thực nghiệm** nhưng giữ nguyên cấu hình, dùng `--force` để tái sinh checkpoint vì `config_hash` không bao gồm mã nguồn. Có thể chạy `--full` tuần tự hoặc chia ô thành nhiều tiến trình ngoài sandbox rồi gọi `--aggregate --full`. Không thay seed, σ, kịch bản hay số hộ để rút thời gian.

## Đo lại cho P2b (trước lưới đầy đủ)

Sau khi thêm so chính sách xác suất−θ, độ phủ và Brier/ECE, 18 checkpoint `--quick --force` trong [`e4_robustness.json`](../../artifacts/results/e4_robustness.json) ghi trung bình **14,925 giây/ô** (tổng thời gian xử lý từng ô **268,644 giây**). Ngoại suy không đổi lưới: `14,924689 × 240 / 60 ≈ 59,7 phút` chạy tuần tự cho E4 đầy đủ. E1 nhiều seed đã chạy 20/20; tổng `seconds` trong [`e1_multiseed.json`](../../artifacts/results/e1_multiseed.json) và các checkpoint là khoảng **681 giây = 11,35 phút**. Vì vậy `exp-all` tuần tự cần tối thiểu khoảng **71 phút** cho riêng E1 nhiều seed và E4 theo số đo này, chưa kể E1/E2/E3 đơn seed, tổng hợp và E5. Ước lượng E4 chỉ lấy S0/S1 quick; S2/S3 chưa được đo trong sandbox, và tranh CPU/RAM khi chạy nhiều tiến trình có thể làm lệch thời gian thực.
