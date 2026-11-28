# Đặc tả use case

Các trường và thứ tự theo bảng đặc tả trong mẫu của giảng viên. UC01, UC02, UC07, UC09 theo đặc tả gốc tại `docs/rules/UC.md`; UC03–UC06, UC08, UC10 **suy ra từ hiện thực**, kèm nguồn mã/test. Tác nhân chính là chủ ngân sách đã đăng nhập, trừ thao tác công khai được ghi rõ.

## UC01 — Đặt hoặc sửa hạn mức (thân bài)

| Trường | Đặc tả |
|---|---|
| Mục đích | Tạo hạn mức tổng hoặc theo nhóm cho kỳ. |
| Mô tả | Lưu mỗi thay đổi thành phiên bản; không ghi đè lịch sử (BR01–BR04). |
| Tác nhân | Chủ ngân sách. |
| Điều kiện trước | Đã đăng nhập; kỳ đang mở. |
| Điều kiện sau | Phiên bản mới có hiệu lực; phiên bản trước còn truy vết. |
| Luồng chính | Nhập hạn mức → kiểm tra số dương/phạm vi → lưu phiên bản → hiển thị hạn mức hiện hành. |
| Luồng phụ | Nếu tổng hạn mức nhóm lớn hơn tổng, hiện nhắc và cho tiếp tục hoặc sửa. |
| Luồng ngoại lệ | Số tiền không hợp lệ hoặc kỳ không thuộc người dùng thì từ chối. |
| Nguồn | `docs/rules/UC.md:UC01`; `app/services/period_service.py`; `tests/test_p4_stage_b_api.py::test_br01_br02_br03_period_limit_and_warning`. |

## UC02 — Ghi giao dịch (thân bài)

| Trường | Đặc tả |
|---|---|
| Mục đích | Ghi khoản thu/chi vào kỳ. |
| Mô tả | Kiểm tra giao dịch, lưu thời điểm nhập riêng để áp dụng BR06. |
| Tác nhân | Chủ ngân sách. |
| Điều kiện trước | Kỳ đang mở. |
| Điều kiện sau | Giao dịch được lưu; chi lũy kế và mốc dự báo kế tiếp dùng dữ liệu hợp lệ. |
| Luồng chính | Nhập ngày, số tiền, loại, nhóm, phương thức → kiểm tra BR05 → lưu giao dịch cùng `entered_at`. |
| Luồng phụ | Nghi trùng thì hỏi xác nhận (BR08); giao dịch đủ điều kiện được đưa vào rà soát (BR16). |
| Luồng ngoại lệ | Ngày tương lai, tiền không dương hoặc dữ liệu sai thì từ chối. |
| Nguồn | `docs/rules/UC.md:UC02`; `app/services/tx_service.py:create_transaction`; `tests/test_p4_stage_b_api.py::test_br05_br06_br08_transaction_duplicate_force_and_as_of`. |

## UC03 — Sửa hoặc xóa giao dịch (Phụ lục A)

| Trường | Đặc tả |
|---|---|
| Mục đích | Điều chỉnh giao dịch đã ghi mà vẫn giữ lịch sử. |
| Mô tả | Sửa/xóa mềm bằng bản ghi revision (BR07). |
| Tác nhân | Chủ ngân sách. |
| Điều kiện trước | Giao dịch thuộc người dùng. |
| Điều kiện sau | Bản hiện hành đổi; phiên bản gốc/cảnh báo đã phát không bị viết lại. |
| Luồng chính | Chọn giao dịch → nhập thay đổi → kiểm tra → thêm revision. |
| Luồng phụ | Xóa tạo revision có `is_deleted`. |
| Luồng ngoại lệ | Sau đóng kỳ, thiếu lý do thì từ chối. |
| Nguồn | Suy ra từ hiện thực: `app/services/tx_service.py:revise_transaction`; `tests/test_p4_stage_b_quality.py::test_br07_revision_delete_keeps_frozen_alert_and_closed_reason`. |

## UC04 — Quản lý nhóm chi (Phụ lục A)

| Trường | Đặc tả |
|---|---|
| Mục đích | Tạo, đổi tên hoặc lưu trữ nhóm chi. |
| Mô tả | Nhóm thuộc một người dùng; nhóm lưu trữ không bị xóa vật lý. |
| Tác nhân | Chủ ngân sách. |
| Điều kiện trước | Đã đăng nhập. |
| Điều kiện sau | Nhóm được tạo/cập nhật trong phạm vi chủ sở hữu. |
| Luồng chính | Mở quản lý nhóm → nhập tên → lưu. |
| Luồng phụ | Lưu trữ nhóm không còn dùng. |
| Luồng ngoại lệ | Tên trùng trong cùng người dùng hoặc ID chéo chủ sở hữu bị từ chối. |
| Nguồn | Suy ra từ hiện thực: `app/services/category_service.py`; `tests/test_p4_stage_b_api.py::test_br19_cross_user_period_category_forecast_alert_is_404`. |

## UC05 — Xem tổng quan ngân sách và chi lũy kế (Phụ lục A)

| Trường | Đặc tả |
|---|---|
| Mục đích | Theo dõi hạn mức, giao dịch và cảnh báo của kỳ. |
| Mô tả | Truy vấn dữ liệu của kỳ thuộc người dùng. |
| Tác nhân | Chủ ngân sách. |
| Điều kiện trước | Đã đăng nhập; có hoặc chưa có kỳ. |
| Điều kiện sau | Hiển thị tổng quan; không thay đổi dữ liệu. |
| Luồng chính | Chọn kỳ → tải overview → xem chi lũy kế/hạn mức. |
| Luồng phụ | Kỳ rỗng hiển thị trạng thái rỗng. |
| Luồng ngoại lệ | Kỳ không thuộc người dùng trả 404. |
| Nguồn | Suy ra từ hiện thực: `app/routers/periods.py:overview`; `tests/e2e/test_smoke_stage_a.py::test_smoke_stage_a`. |

## UC06 — Xem dự báo cuối kỳ (Phụ lục A)

| Trường | Đặc tả |
|---|---|
| Mục đích | Ước lượng tổng chi cuối kỳ tại ngày mốc. |
| Mô tả | Dự báo chỉ dùng giao dịch phát sinh và nhập không muộn hơn ngày mốc (BR06, BR09, BR10). |
| Tác nhân | Chủ ngân sách. |
| Điều kiện trước | Kỳ thuộc người dùng; có thể không có lịch sử. |
| Điều kiện sau | Lưu snapshot dự báo theo mốc và phiên bản hạn mức. |
| Luồng chính | Chọn chạy mốc → tạo đặc trưng as-of → dự báo → lưu snapshot. |
| Luồng phụ | Thiếu lịch sử thì dùng phương án dự phòng với độ tin cậy thấp. |
| Luồng ngoại lệ | Mốc không hợp lệ hoặc truy cập chéo bị từ chối. |
| Nguồn | Suy ra từ hiện thực: `app/services/forecast_service.py:run_forecast`; `tests/test_p4_stage_b_api.py::test_br10_fake_predictor_receives_as_of_features`. |

## UC07 — Xử lý cảnh báo (thân bài)

| Trường | Đặc tả |
|---|---|
| Mục đích | Xem giải thích cảnh báo và ghi quyết định. |
| Mô tả | Cảnh báo lưu snapshot dự báo/hạn mức; điều kiện phát lại tuân BR11–BR13. |
| Tác nhân | Chủ ngân sách. |
| Điều kiện trước | Có cảnh báo đang mở của kỳ. |
| Điều kiện sau | Lưu quyết định; cảnh báo chuyển trạng thái tương ứng. |
| Luồng chính | Xem dự báo/hạn mức/lý do → xác nhận → chọn hoãn chi, điều chỉnh hạn mức hoặc giữ nguyên. |
| Luồng phụ | Hoãn xem để cảnh báo còn mở; điều chỉnh hạn mức chuyển sang UC01. |
| Luồng ngoại lệ | Bác bỏ không có lý do bị từ chối (BR14). |
| Nguồn | `docs/rules/UC.md:UC07`; `app/services/alert_service.py:decide_alert`; `tests/test_p4_stage_a_domain.py::test_br14_reject_reason_and_adjusted_limit_required`. |

## UC08 — Rà soát giao dịch vượt ngưỡng (Phụ lục A)

| Trường | Đặc tả |
|---|---|
| Mục đích | Rà soát giao dịch được hệ thống gợi ý. |
| Mô tả | Gợi ý mang tính tư vấn, không chặn giao dịch (BR16). |
| Tác nhân | Chủ ngân sách. |
| Điều kiện trước | Có giao dịch đang chờ rà soát. |
| Điều kiện sau | Trạng thái được ghi là đã rà soát. |
| Luồng chính | Mở danh sách → xem giao dịch và lý do → xác nhận đã rà soát. |
| Luồng phụ | Thiếu mẫu tối thiểu thì không đưa ra gợi ý. |
| Luồng ngoại lệ | Giao dịch khác chủ sở hữu không hiển thị. |
| Nguồn | Suy ra từ hiện thực: `app/services/tx_service.py:mark_reviewed`; `tests/test_p4_stage_a_domain.py::test_br16_review_is_advisory_and_needs_three_category_samples`. |

## UC09 — Đóng kỳ và đối chiếu (thân bài)

| Trường | Đặc tả |
|---|---|
| Mục đích | Khóa kỳ và so kết quả thực tế với dự báo/cảnh báo. |
| Mô tả | Tính tổng thực tế, cả hai định nghĩa vượt và phân loại kết quả (BR17–BR18). |
| Tác nhân | Chủ ngân sách. |
| Điều kiện trước | Kỳ đã đến ngày cuối. |
| Điều kiện sau | Kỳ đóng; kết quả đối chiếu bất biến được lưu. |
| Luồng chính | Đóng kỳ → tính tổng → so hạn mức tại lúc đóng và lúc cảnh báo → đối chiếu dự báo, cảnh báo, quyết định. |
| Luồng phụ | Giao dịch nhập muộn được bổ sung trước đóng. |
| Luồng ngoại lệ | Đóng quá sớm hoặc kỳ không thuộc người dùng bị từ chối. |
| Nguồn | `docs/rules/UC.md:UC09`; `app/services/close_service.py:close_period`; `tests/test_p4_stage_a_domain.py::test_br18_both_exceed_definitions_and_timely_alert`. |

## UC10 — Xem lịch sử phiên bản và quyết định (Phụ lục A)

| Trường | Đặc tả |
|---|---|
| Mục đích | Truy vết revision, hạn mức và quyết định theo kỳ. |
| Mô tả | Trả các sự kiện đã lưu theo thời gian. |
| Tác nhân | Chủ ngân sách. |
| Điều kiện trước | Đã đăng nhập và chọn kỳ thuộc mình. |
| Điều kiện sau | Hiển thị danh sách; không thay đổi dữ liệu. |
| Luồng chính | Mở lịch sử → tải audit → xem loại sự kiện, thời điểm và tham chiếu. |
| Luồng phụ | Kỳ chưa có sự kiện hiển thị danh sách rỗng. |
| Luồng ngoại lệ | ID kỳ của người khác trả 404. |
| Nguồn | Suy ra từ hiện thực: `app/services/audit_service.py:period_audit`; `tests/e2e/test_smoke_stage_b.py::test_stage_b_transaction_decision_close_and_audit_flow`. |

## Đặc tả lớp trọng yếu (thân bài)

| Lớp | Thuộc tính (tên: kiểu; kích thước) | Phương thức thật | Điều kiện/luồng |
|---|---|---|---|
| BudgetPeriod | `id:int`; `user_id:int`; `year:int`; `month:int`; `status:String(16)`; `simulated_today:Date?`; `created_at:DateTime` | Không có phương thức nghiệp vụ trong model | Tạo bởi `period_service`; chỉ tháng lịch hợp lệ (BR01). |
| TransactionRecord | `id:int`; `period_id:int`; `category_id:int?`; `txn_date:Date`; `entered_at:DateTime`; `amount_vnd:int`; `kind:String(16)`; `method:String(80)`; `review_status:String(16)` | Không có phương thức nghiệp vụ trong model | Ghi bởi `tx_service.create_transaction`; kiểm tra BR05/06/08/16. |
| Forecast | `id:int`; `period_id:int`; `budget_limit_id:int`; `mark_day:int`; `data_as_of:Date`; các giá trị VND `int`; `p_exceed:Float?`; `method:String(80)`; `confidence:String(32)`; `details:JSON` | Không có phương thức nghiệp vụ trong model | Snapshot do `forecast_service.run_forecast`, đặc trưng as-of (BR06, BR09–11). |
| Alert | `id:int`; `period_id:int`; `forecast_id:int`; `budget_limit_id:int`; `status:String(16)`; `issued_on:Date`; các giá trị VND `int`; `details:JSON` | Không có phương thức nghiệp vụ trong model | Phát bởi `alert_service.maybe_issue_alert`; nội dung snapshot không viết lại (BR04, BR11–13). |

Các lớp domain và model còn lại được liệt kê tại Phụ lục B theo nguồn `docs/report/code_inventory.md`; chữ `?` biểu thị cho phép NULL. Phần lớn ORM model chỉ chứa dữ liệu và không khai báo phương thức nghiệp vụ riêng.
