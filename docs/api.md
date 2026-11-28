# API quản lý ngân sách

API dùng tiền **số nguyên đồng (₫)** và ngày ISO `YYYY-MM-DD`. Ở chế độ phát triển, `/docs` là mục lục endpoint tĩnh, `/redoc` chuyển tới đó và `/openapi.json` chứa đặc tả máy đọc được; chế độ production tắt cả ba đường dẫn. Route riêng tư cần `Authorization: Bearer <access_token>`; truy cập tài nguyên của người khác trả `404`.

## Khởi động trên PowerShell

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python scripts/tasks.py setup
$env:BUDGET_DATABASE_URL = 'sqlite:///budget.db'
$env:JWT_SECRET = '<khoa-ngau-nhien-dai-cua-ban>'
python scripts/tasks.py run
```

Nếu không kích hoạt venv, dùng `.\.venv\Scripts\python.exe` thay `python`. `make run` gọi cùng lệnh trên máy có GNU Make. Ứng dụng đọc `JWT_SECRET` từ biến môi trường, hoặc từ `.env` ở gốc repo nếu biến môi trường chưa có; không commit `.env`. Các biến khác như `APP_ENV`, `BUDGET_DATABASE_URL`, `CORS_ALLOWED_ORIGINS` vẫn đặt trong môi trường. `APP_ENV=production` yêu cầu khóa JWT và tắt `/docs`, `/redoc`, `/openapi.json`. CORS mặc định chỉ dùng cùng origin; nếu cần frontend ở origin khác, đặt danh sách HTTP(S) tường minh trong `CORS_ALLOWED_ORIGINS`, phân tách bằng dấu phẩy. `BUDGET_DATABASE_URL` mặc định là `sqlite:///budget.db`; cần chạy migration trước khi dùng DB mới. Body HTTP quá 1 MiB trả `413`; đăng nhập sai liên tiếp có thể trả `429`.

## Endpoint

| Method | Đường dẫn | Tác dụng |
|---|---|---|
| POST | `/api/auth/register`, `/api/auth/login` | Tạo tài khoản, đăng nhập; trả JWT có hạn |
| GET | `/api/me` | Xem tài khoản hiện tại |
| POST, GET | `/api/periods` | Tạo, liệt kê kỳ tháng |
| GET | `/api/periods/{period_id}/overview` | Lũy kế theo đồng hồ hiện tại |
| POST, GET | `/api/periods/{period_id}/limits` | Thêm phiên bản hạn mức, xem lịch sử |
| POST, GET | `/api/categories` | Tạo, liệt kê nhóm chi |
| PATCH, DELETE | `/api/categories/{category_id}` | Đổi tên, lưu trữ nhóm chi |
| POST, GET | `/api/periods/{period_id}/transactions` | Ghi, xem giao dịch |
| PATCH, DELETE | `/api/transactions/{transaction_id}` | Tạo revision sửa/xóa mềm; sau đóng kỳ cần lý do |
| GET | `/api/periods/{period_id}/review` | Gợi ý giao dịch cần rà soát |
| POST | `/api/transactions/{transaction_id}/review` | Đánh dấu đã rà soát |
| POST | `/api/periods/{period_id}/forecasts/run` | Dự báo tại mốc; cùng kỳ/mốc/phiên bản hạn mức thì trả snapshot cũ |
| GET | `/api/periods/{period_id}/forecasts` | Xem dự báo và `limitations[]` |
| GET | `/api/alerts` | Xem cảnh báo; có thể lọc `?period_id=` |
| POST | `/api/alerts/{alert_id}/decision` | Xác nhận, bác bỏ hoặc hoãn; có thể chỉnh hạn mức |
| POST | `/api/periods/{period_id}/close` | Đóng kỳ sau ngày cuối tháng |
| GET | `/api/periods/{period_id}/reconciliation`, `/api/periods/{period_id}/audit` | Đối chiếu, truy vết |
| GET | `/api/lab/results`, `/api/lab/model` | Metadata và chỉ số chọn lọc đọc từ `artifacts/results/` |
| POST | `/api/demo/seed`, `/api/demo/advance`, `/api/demo/reset` | Chỉ có khi `DEMO_MODE=true`; tạo dữ liệu thử, tiến đồng hồ, tạo lại bản demo cô lập |
| GET | `/api/health` | Kiểm tra tiến trình API và cờ `demo_mode` |

`scripts/tasks.py run` tự chạy `alembic upgrade head` cho DB đã cấu hình. `/api/lab/results` trả các chỉ số chọn lọc nguyên từ JSON nghiên cứu. `/api/demo/reset` cần token của tài khoản demo và trả token mới cùng `seed_fingerprint`; ID tài khoản đổi nhưng nội dung dữ liệu mô phỏng chuẩn hóa khớp byte với lần seed đầu (quyết định 019).

`/api/auth/register`, `/api/auth/login`, `/api/lab/*`, `/api/health` và `/api/demo/seed` là công khai. Những route còn lại yêu cầu token. `demo/seed` mặc định tạo tài khoản ngẫu nhiên và trả token; có thể nhận `email`, `password` của người gọi để sau đó thử `/api/auth/login`. Mật khẩu chỉ được lưu dưới dạng băm Argon2id và không có trong response.

## Ví dụ luồng chính

Các số tiền và ID dưới đây chỉ **minh họa cấu trúc API**, không phải kết quả nghiên cứu. Khi bật demo, có thể dùng `DEMO_TODAY=2026-11-01` để thử tháng 30 ngày. Trên Windows, chạy `python scripts/demo_flow.py` để tự kiểm chứng toàn bộ luồng với Uvicorn và DB tạm.

```http
POST /api/demo/seed
Content-Type: application/json

{"email":"demo@example.test","password":"mat-khau-thu-nghiem"}
```

Response `201` gồm `user_id`, `period_id`, `history_months`, `simulated_today`, `access_token`, `token_type`, `seed` và `disclaimer`. Dùng cùng email/mật khẩu với `POST /api/auth/login` để nhận token mới. Từ đây thêm `Authorization: Bearer <token>`.

Ví dụ trích đoạn response `201`:

```json
{"user_id":1,"period_id":7,"history_months":6,"simulated_today":"2026-11-01","access_token":"<JWT>","token_type":"bearer"}
```

```http
POST /api/periods/7/transactions
Content-Type: application/json
Authorization: Bearer <token>

{"txn_date":"2026-11-01","amount_vnd":100000,"method":"cash"}
```

Response `201` trả `id`, `period_id`, `txn_date`, `entered_at`, `amount_vnd`, `review_status`, `review_reasons`. Nếu nghi trùng, API trả `409 needs_confirmation`; gửi lại với `"force":true` để ghi. `txn_date` và ngày nhập đều phải không sau đồng hồ hiện tại; dự báo tại ngày `d` chỉ tính giao dịch có **cả hai ngày ≤ d**.

Ví dụ trích đoạn response `201`:

```json
{"id":12,"period_id":7,"txn_date":"2026-11-01","amount_vnd":100000,"review_status":"none","review_reasons":[]}
```

```http
POST /api/demo/advance
Content-Type: application/json
Authorization: Bearer <token>

{"to_mark":true}
```

Response `200` gồm `simulated_today` và `forecasts[]`. Có thể gửi `{"days":N}` thay cho `to_mark`; mọi mốc 10/15/20/25 đi qua đều tự chạy dự báo. Dự báo có `point_vnd`, khoảng 80%/90%, `p_exceed`, `method`, `data_as_of`, `contributions` và `limitations[]`. `p_exceed` chỉ là ước lượng hiệu chuẩn trên dữ liệu mô phỏng; chính sách cảnh báo mặc định dùng `theta`.

Ví dụ trích đoạn response `200`:

```json
{"simulated_today":"2026-11-10","forecasts":[{"mark_day":10,"point_vnd":120000,"method":"lr","limitations":["Residuals from train-only model on validation; final model refit on train+validation, so formal split-conformal coverage is not guaranteed after refit."]}]}
```

```http
POST /api/alerts/3/decision
Content-Type: application/json
Authorization: Bearer <token>

{"choice":"confirm","action":"adjust_limit","new_limit_vnd":200000}
```

Response `200` có `new_limit_id` và `alert_status`; điều chỉnh tạo phiên bản hạn mức mới. Bác bỏ (`"choice":"reject"`) bắt buộc `reason` khác rỗng. Sau ngày cuối tháng, gọi `POST /api/periods/7/close`, rồi `GET /api/periods/7/reconciliation` và `GET /api/periods/7/audit`. Đối chiếu hiển thị cả hạn mức lúc cảnh báo và lúc đóng kỳ.

Ví dụ trích đoạn response `200`:

```json
{"alert_id":3,"choice":"confirm","action":"adjust_limit","new_limit_id":9,"alert_status":"resolved"}
```

## Mã lỗi

| HTTP | `code` thường gặp | Ý nghĩa |
|---|---|---|
| 401 | `authentication_required`, `invalid_token`, `invalid_credentials` | Thiếu/sai/hết hạn token hoặc sai thông tin đăng nhập |
| 404 | `not_found` | Không tồn tại hoặc không thuộc người dùng hiện tại |
| 409 | `needs_confirmation`, `conflict`, `period_closed`, `limit_required` | Cần xác nhận nghi trùng hoặc trạng thái dữ liệu xung đột |
| 413 | `body_too_large` | Body vượt 1 MiB |
| 422 | `invalid_input`, `invalid_mark`, `future_mark` | Dữ liệu hoặc mốc không hợp lệ |
| 429 | `login_rate_limited` | Đăng nhập sai quá nhiều lần trong một phút; thử lại sau |

Lỗi trả JSON có `code` và `message` tiếng Việt; lỗi nội bộ không trả stack trace. Dữ liệu mô phỏng **chỉ áp dụng cho các kịch bản đã tạo**. API lab chỉ công bố metadata đã chọn; dữ liệu ngân hàng Berka là dòng tiền ra tài khoản, không phải chi tiêu hộ gia đình có phân loại.
