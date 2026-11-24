# Truy vết quy tắc nghiệp vụ

P1 mới triển khai logic mô phỏng, đặc trưng, dự báo và cảnh báo nghiên cứu. Các BR còn lại sẽ có kiểm thử khi triển khai ứng dụng P4–P5.

| BR | Trạng thái P1 | Test hoặc lý do N/A |
| --- | --- | --- |
| BR01 | N/A | Quản lý kỳ của ứng dụng thuộc P4. |
| BR02 | N/A | Hạn mức nhóm của ứng dụng thuộc P4. |
| BR03 | N/A | Phiên bản hạn mức và trigger thuộc P4. |
| BR04 | N/A | Cảnh báo có phiên bản hạn mức thuộc P4. |
| BR05 | N/A | API ghi giao dịch thuộc P4. |
| BR06 | Test một phần | `test_br06_future_columns_cannot_change_features`, `test_br06_residual_probability_ignores_test_outcomes`; kiểm tra ngày nhập giao dịch trong cơ sở dữ liệu thuộc P4. |
| BR07 | N/A | Phiên bản giao dịch, xóa mềm và trigger thuộc P4. |
| BR08 | N/A | Hỏi người dùng khi nghi trùng thuộc P5. |
| BR09 | Test | `test_br09_fixed_marks_use_observed_cumulative` và test BR06. |
| BR10 | Test | `test_br10_typical_ratio_learned_from_training_rows`. |
| BR11 | Test | `test_br11_tune_theta_selects_first_zero_cost_threshold`, `test_br11_period_losses_match_notebook_cost`, `test_br11_policy_selection_requires_all_locked_conditions`. |
| BR12 | Test một phần | `test_br12_forecast_contract_rejects_future_entries` kiểm tra hợp đồng dự báo và đóng góp LR; nội dung cảnh báo trong ứng dụng thuộc P4–P5. |
| BR13 | N/A | Trạng thái cảnh báo mở và phát lại thuộc P4. |
| BR14 | N/A | Quyết định người dùng và trigger thuộc P4–P5. |
| BR15 | N/A | Lưu cảnh báo bác bỏ và đối chiếu thuộc P4. |
| BR16 | N/A | Danh sách rà soát thuộc P4–P5. |
| BR17 | N/A | Đóng kỳ và sửa sau đóng thuộc P4. |
| BR18 | N/A | Quy tắc nghiệp vụ còn Cần chốt; đối chiếu thuộc P4. |
| BR19 | N/A | Cô lập người dùng của API thuộc P4. |
