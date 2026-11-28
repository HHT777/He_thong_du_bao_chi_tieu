# Đặc tả use case

Các trường và thứ tự theo bảng đặc tả trong mẫu của giảng viên. UC01, UC02, UC07, UC09 theo đặc tả gốc tại `docs/rules/UC.md`; UC03–UC06, UC08, UC10 **suy ra từ hiện thực**, kèm nguồn mã/test. Tác nhân chính là chủ ngân sách đã đăng nhập, trừ thao tác công khai được ghi rõ.

### USE CASE 01: Đặt hoặc sửa hạn mức

| Thành phần | Nội dung |
| --- | --- |
| **Mô tả** | **Mục tiêu**: Tạo hạn mức tổng hoặc theo nhóm cho kỳ.<br>**Mô tả**: Lưu mỗi thay đổi thành phiên bản; không ghi đè lịch sử (BR01–BR04). |
| **Tiền điều kiện** | Đã đăng nhập; kỳ đang mở. |
| **Hậu điều kiện** | Phiên bản mới có hiệu lực; phiên bản trước còn truy vết. |
| **Actor chính** | Chủ ngân sách. |
| **Actor phụ** | Không |
| **Nguồn** | `docs/rules/UC.md:UC01`; `app/services/period_service.py`; `tests/test_p4_stage_b_api.py::test_br01_br02_br03_period_limit_and_warning`. |

#### Basic Flow

| Chủ ngân sách | Hệ thống |
| --- | --- |
| **1.** Nhập hạn mức |  |
|  | **2.** kiểm tra số dương/phạm vi |
|  | **3.** lưu phiên bản |
|  | **4.** hiển thị hạn mức hiện hành. |
|  | **5.** Hoàn tất: Phiên bản mới có hiệu lực; phiên bản trước còn truy vết. |

#### Alternative Flow

| Chủ ngân sách | Hệ thống |
| --- | --- |
|  | • Hiển thị cảnh báo khi tổng hạn mức nhóm vượt tổng. |
| • Chọn tiếp tục hoặc sửa hạn mức. |  |

#### Exception Flow

| Chủ ngân sách | Hệ thống |
| --- | --- |
|  | • Số tiền không hợp lệ hoặc kỳ không thuộc người dùng thì từ chối. |

### USE CASE 02: Ghi giao dịch

| Thành phần | Nội dung |
| --- | --- |
| **Mô tả** | **Mục tiêu**: Ghi khoản thu/chi vào kỳ.<br>**Mô tả**: Kiểm tra giao dịch, lưu thời điểm nhập riêng để áp dụng BR06. |
| **Tiền điều kiện** | Kỳ đang mở. |
| **Hậu điều kiện** | Giao dịch được lưu; chi lũy kế và mốc dự báo kế tiếp dùng dữ liệu hợp lệ. |
| **Actor chính** | Chủ ngân sách. |
| **Actor phụ** | Không |
| **Nguồn** | `docs/rules/UC.md:UC02`; `app/services/tx_service.py:create_transaction`; `tests/test_p4_stage_b_api.py::test_br05_br06_br08_transaction_duplicate_force_and_as_of`. |

#### Basic Flow

| Chủ ngân sách | Hệ thống |
| --- | --- |
| **1.** Nhập ngày, số tiền, loại, nhóm, phương thức |  |
|  | **2.** kiểm tra BR05 |
|  | **3.** lưu giao dịch cùng `entered_at`. |
|  | **4.** Hoàn tất: Giao dịch được lưu; chi lũy kế và mốc dự báo kế tiếp dùng dữ liệu hợp lệ. |

#### Alternative Flow

| Chủ ngân sách | Hệ thống |
| --- | --- |
|  | • Yêu cầu xác nhận do giao dịch nghi trùng. |
|  | • Đưa giao dịch đủ điều kiện vào danh sách rà soát. |

#### Exception Flow

| Chủ ngân sách | Hệ thống |
| --- | --- |
|  | • Ngày tương lai, tiền không dương hoặc dữ liệu sai thì từ chối. |

### USE CASE 03: Sửa hoặc xóa giao dịch

| Thành phần | Nội dung |
| --- | --- |
| **Mô tả** | **Mục tiêu**: Điều chỉnh giao dịch đã ghi mà vẫn giữ lịch sử.<br>**Mô tả**: Sửa/xóa mềm bằng bản ghi revision (BR07). |
| **Tiền điều kiện** | Giao dịch thuộc người dùng. |
| **Hậu điều kiện** | Bản hiện hành đổi; phiên bản gốc/cảnh báo đã phát không bị viết lại. |
| **Actor chính** | Chủ ngân sách. |
| **Actor phụ** | Không |
| **Nguồn** | Suy ra từ hiện thực: `app/services/tx_service.py:revise_transaction`; `tests/test_p4_stage_b_quality.py::test_br07_revision_delete_keeps_frozen_alert_and_closed_reason`. |

#### Basic Flow

| Chủ ngân sách | Hệ thống |
| --- | --- |
| **1.** Chọn giao dịch |  |
| **2.** nhập thay đổi |  |
|  | **3.** kiểm tra |
|  | **4.** thêm revision. |
|  | **5.** Hoàn tất: Bản hiện hành đổi; phiên bản gốc/cảnh báo đã phát không bị viết lại. |

#### Alternative Flow

| Chủ ngân sách | Hệ thống |
| --- | --- |
|  | • Xóa tạo revision có `is_deleted`. |

#### Exception Flow

| Chủ ngân sách | Hệ thống |
| --- | --- |
|  | • Sau đóng kỳ, thiếu lý do thì từ chối. |

### USE CASE 04: Quản lý nhóm chi

| Thành phần | Nội dung |
| --- | --- |
| **Mô tả** | **Mục tiêu**: Tạo, đổi tên hoặc lưu trữ nhóm chi.<br>**Mô tả**: Nhóm thuộc một người dùng; nhóm lưu trữ không bị xóa vật lý. |
| **Tiền điều kiện** | Đã đăng nhập. |
| **Hậu điều kiện** | Nhóm được tạo/cập nhật trong phạm vi chủ sở hữu. |
| **Actor chính** | Chủ ngân sách. |
| **Actor phụ** | Không |
| **Nguồn** | Suy ra từ hiện thực: `app/services/category_service.py`; `tests/test_p4_stage_b_api.py::test_br19_cross_user_period_category_forecast_alert_is_404`. |

#### Basic Flow

| Chủ ngân sách | Hệ thống |
| --- | --- |
| **1.** Mở quản lý nhóm |  |
| **2.** nhập tên |  |
|  | **3.** lưu. |
|  | **4.** Hoàn tất: Nhóm được tạo/cập nhật trong phạm vi chủ sở hữu. |

#### Alternative Flow

| Chủ ngân sách | Hệ thống |
| --- | --- |
| • Yêu cầu lưu trữ nhóm. |  |
|  | • Đánh dấu nhóm đã lưu trữ. |

#### Exception Flow

| Chủ ngân sách | Hệ thống |
| --- | --- |
|  | • Tên trùng trong cùng người dùng hoặc ID chéo chủ sở hữu bị từ chối. |

### USE CASE 05: Xem tổng quan ngân sách và chi lũy kế

| Thành phần | Nội dung |
| --- | --- |
| **Mô tả** | **Mục tiêu**: Theo dõi hạn mức, giao dịch và cảnh báo của kỳ.<br>**Mô tả**: Truy vấn dữ liệu của kỳ thuộc người dùng. |
| **Tiền điều kiện** | Đã đăng nhập; có hoặc chưa có kỳ. |
| **Hậu điều kiện** | Hiển thị tổng quan; không thay đổi dữ liệu. |
| **Actor chính** | Chủ ngân sách. |
| **Actor phụ** | Không |
| **Nguồn** | Suy ra từ hiện thực: `app/routers/periods.py:overview`; `tests/e2e/test_smoke_stage_a.py::test_smoke_stage_a`. |

#### Basic Flow

| Chủ ngân sách | Hệ thống |
| --- | --- |
| **1.** Chọn kỳ |  |
|  | **2.** tải overview |
| **3.** xem chi lũy kế/hạn mức. |  |
|  | **4.** Hoàn tất: Hiển thị tổng quan; không thay đổi dữ liệu. |

#### Alternative Flow

| Chủ ngân sách | Hệ thống |
| --- | --- |
|  | • Hiển thị trạng thái danh sách rỗng. |

#### Exception Flow

| Chủ ngân sách | Hệ thống |
| --- | --- |
|  | • Kỳ không thuộc người dùng trả 404. |

### USE CASE 06: Xem dự báo cuối kỳ

| Thành phần | Nội dung |
| --- | --- |
| **Mô tả** | **Mục tiêu**: Ước lượng tổng chi cuối kỳ tại ngày mốc.<br>**Mô tả**: Dự báo chỉ dùng giao dịch phát sinh và nhập không muộn hơn ngày mốc (BR06, BR09, BR10). |
| **Tiền điều kiện** | Kỳ thuộc người dùng; có thể không có lịch sử. |
| **Hậu điều kiện** | Lưu snapshot dự báo theo mốc và phiên bản hạn mức. |
| **Actor chính** | Chủ ngân sách. |
| **Actor phụ** | Không |
| **Nguồn** | Suy ra từ hiện thực: `app/services/forecast_service.py:run_forecast`; `tests/test_p4_stage_b_api.py::test_br10_fake_predictor_receives_as_of_features`. |

#### Basic Flow

| Chủ ngân sách | Hệ thống |
| --- | --- |
| **1.** Chọn chạy mốc |  |
|  | **2.** tạo đặc trưng as-of |
|  | **3.** dự báo |
|  | **4.** lưu snapshot. |
|  | **5.** Hoàn tất: Lưu snapshot dự báo theo mốc và phiên bản hạn mức. |

#### Alternative Flow

| Chủ ngân sách | Hệ thống |
| --- | --- |
|  | • Dùng phương án dự phòng với độ tin cậy thấp. |

#### Exception Flow

| Chủ ngân sách | Hệ thống |
| --- | --- |
|  | • Mốc không hợp lệ hoặc truy cập chéo bị từ chối. |

### USE CASE 07: Xử lý cảnh báo

| Thành phần | Nội dung |
| --- | --- |
| **Mô tả** | **Mục tiêu**: Xem giải thích cảnh báo và ghi quyết định.<br>**Mô tả**: Cảnh báo lưu snapshot dự báo/hạn mức; điều kiện phát lại tuân BR11–BR13. |
| **Tiền điều kiện** | Có cảnh báo đang mở của kỳ. |
| **Hậu điều kiện** | Lưu quyết định; cảnh báo chuyển trạng thái tương ứng. |
| **Actor chính** | Chủ ngân sách. |
| **Actor phụ** | Không |
| **Nguồn** | `docs/rules/UC.md:UC07`; `app/services/alert_service.py:decide_alert`; `tests/test_p4_stage_a_domain.py::test_br14_reject_reason_and_adjusted_limit_required`. |

#### Basic Flow

| Chủ ngân sách | Hệ thống |
| --- | --- |
| **1.** Xem dự báo/hạn mức/lý do |  |
| **2.** xác nhận |  |
| **3.** chọn hoãn chi, điều chỉnh hạn mức hoặc giữ nguyên. |  |
|  | **4.** Hoàn tất: Lưu quyết định; cảnh báo chuyển trạng thái tương ứng. |

#### Alternative Flow

| Chủ ngân sách | Hệ thống |
| --- | --- |
| • Chọn hoãn xử lý. |  |
|  | • Giữ cảnh báo ở trạng thái mở. |
| • Chọn điều chỉnh hạn mức. |  |
|  | • Chuyển sang luồng UC01. |

#### Exception Flow

| Chủ ngân sách | Hệ thống |
| --- | --- |
|  | • Bác bỏ không có lý do bị từ chối (BR14). |

### USE CASE 08: Rà soát giao dịch vượt ngưỡng

| Thành phần | Nội dung |
| --- | --- |
| **Mô tả** | **Mục tiêu**: Rà soát giao dịch được hệ thống gợi ý.<br>**Mô tả**: Gợi ý mang tính tư vấn, không chặn giao dịch (BR16). |
| **Tiền điều kiện** | Có giao dịch đang chờ rà soát. |
| **Hậu điều kiện** | Trạng thái được ghi là đã rà soát. |
| **Actor chính** | Chủ ngân sách. |
| **Actor phụ** | Không |
| **Nguồn** | Suy ra từ hiện thực: `app/services/tx_service.py:mark_reviewed`; `tests/test_p4_stage_a_domain.py::test_br16_review_is_advisory_and_needs_three_category_samples`. |

#### Basic Flow

| Chủ ngân sách | Hệ thống |
| --- | --- |
| **1.** Mở danh sách |  |
| **2.** xem giao dịch và lý do |  |
| **3.** xác nhận đã rà soát. |  |
|  | **4.** Hoàn tất: Trạng thái được ghi là đã rà soát. |

#### Alternative Flow

| Chủ ngân sách | Hệ thống |
| --- | --- |
|  | • Không đưa ra gợi ý rà soát. |

#### Exception Flow

| Chủ ngân sách | Hệ thống |
| --- | --- |
|  | • Giao dịch khác chủ sở hữu không hiển thị. |

### USE CASE 09: Đóng kỳ và đối chiếu

| Thành phần | Nội dung |
| --- | --- |
| **Mô tả** | **Mục tiêu**: Khóa kỳ và so kết quả thực tế với dự báo/cảnh báo.<br>**Mô tả**: Tính tổng thực tế, cả hai định nghĩa vượt và phân loại kết quả (BR17–BR18). |
| **Tiền điều kiện** | Kỳ đã đến ngày cuối. |
| **Hậu điều kiện** | Kỳ đóng; kết quả đối chiếu bất biến được lưu. |
| **Actor chính** | Chủ ngân sách. |
| **Actor phụ** | Không |
| **Nguồn** | `docs/rules/UC.md:UC09`; `app/services/close_service.py:close_period`; `tests/test_p4_stage_a_domain.py::test_br18_both_exceed_definitions_and_timely_alert`. |

#### Basic Flow

| Chủ ngân sách | Hệ thống |
| --- | --- |
| **1.** Đóng kỳ |  |
|  | **2.** tính tổng |
|  | **3.** so hạn mức tại lúc đóng và lúc cảnh báo |
|  | **4.** đối chiếu dự báo, cảnh báo, quyết định. |
|  | **5.** Hoàn tất: Kỳ đóng; kết quả đối chiếu bất biến được lưu. |

#### Alternative Flow

| Chủ ngân sách | Hệ thống |
| --- | --- |
| • Bổ sung giao dịch nhập muộn trước khi đóng kỳ. |  |
|  | • Tính giao dịch trong đối chiếu cuối kỳ. |

#### Exception Flow

| Chủ ngân sách | Hệ thống |
| --- | --- |
|  | • Đóng quá sớm hoặc kỳ không thuộc người dùng bị từ chối. |

### USE CASE 10: Xem lịch sử phiên bản và quyết định

| Thành phần | Nội dung |
| --- | --- |
| **Mô tả** | **Mục tiêu**: Truy vết revision, hạn mức và quyết định theo kỳ.<br>**Mô tả**: Trả các sự kiện đã lưu theo thời gian. |
| **Tiền điều kiện** | Đã đăng nhập và chọn kỳ thuộc mình. |
| **Hậu điều kiện** | Hiển thị danh sách; không thay đổi dữ liệu. |
| **Actor chính** | Chủ ngân sách. |
| **Actor phụ** | Không |
| **Nguồn** | Suy ra từ hiện thực: `app/services/audit_service.py:period_audit`; `tests/e2e/test_smoke_stage_b.py::test_stage_b_transaction_decision_close_and_audit_flow`. |

#### Basic Flow

| Chủ ngân sách | Hệ thống |
| --- | --- |
| **1.** Mở lịch sử |  |
|  | **2.** tải audit |
| **3.** xem loại sự kiện, thời điểm và tham chiếu. |  |
|  | **4.** Hoàn tất: Hiển thị danh sách; không thay đổi dữ liệu. |

#### Alternative Flow

| Chủ ngân sách | Hệ thống |
| --- | --- |
|  | • Hiển thị trạng thái danh sách rỗng. |

#### Exception Flow

| Chủ ngân sách | Hệ thống |
| --- | --- |
|  | • ID kỳ của người khác trả 404. |


## Đặc tả lớp trọng yếu (thân bài)

| Lớp | Thuộc tính (tên: kiểu; kích thước) | Phương thức thật | Điều kiện/luồng |
|---|---|---|---|
| BudgetPeriod | `id:int`; `user_id:int`; `year:int`; `month:int`; `status:String(16)`; `simulated_today:Date?`; `created_at:DateTime` | Không có phương thức nghiệp vụ trong model | Tạo bởi `period_service`; chỉ tháng lịch hợp lệ (BR01). |
| TransactionRecord | `id:int`; `period_id:int`; `category_id:int?`; `txn_date:Date`; `entered_at:DateTime`; `amount_vnd:int`; `kind:String(16)`; `method:String(80)`; `review_status:String(16)` | Không có phương thức nghiệp vụ trong model | Ghi bởi `tx_service.create_transaction`; kiểm tra BR05/06/08/16. |
| Forecast | `id:int`; `period_id:int`; `budget_limit_id:int`; `mark_day:int`; `data_as_of:Date`; các giá trị VND `int`; `p_exceed:Float?`; `method:String(80)`; `confidence:String(32)`; `details:JSON` | Không có phương thức nghiệp vụ trong model | Snapshot do `forecast_service.run_forecast`, đặc trưng as-of (BR06, BR09–11). |
| Alert | `id:int`; `period_id:int`; `forecast_id:int`; `budget_limit_id:int`; `status:String(16)`; `issued_on:Date`; các giá trị VND `int`; `details:JSON` | Không có phương thức nghiệp vụ trong model | Phát bởi `alert_service.maybe_issue_alert`; nội dung snapshot không viết lại (BR04, BR11–13). |

Các lớp domain và model còn lại được liệt kê tại Phụ lục B theo nguồn `docs/report/code_inventory.md`; chữ `?` biểu thị cho phép NULL. Phần lớn ORM model chỉ chứa dữ liệu và không khai báo phương thức nghiệp vụ riêng.
