# Chương 5. Đánh giá

## 5.1 Kiểm thử chức năng và phi chức năng

Bảng test UC được tạo từ `docs/report/test_cases.yaml` và JUnit tại `docs/generated/test_report.md`; trạng thái chưa chạy hoặc chưa tự động hóa không tính Pass. Kiểm thử phi chức năng gồm cô lập dữ liệu, bảo mật API, tính bất biến, responsive và thời gian endpoint. Phép đo hiệu năng hiện dùng TestClient trong tiến trình; chưa phải benchmark qua mạng.

## 5.2 Đánh giá mô hình và cảnh báo

Trên S0 tại ngày 20, WAPE của LR là `{{ n('rq1.s0.lr.wape20') }}`, RF `{{ n('rq1.s0.rf.wape20') }}`, XGB `{{ n('rq1.s0.xgb.wape20') }}`. Chi phí cảnh báo k=3 của LR là `{{ n('rq2.s0.lr.cost3') }}`, RF `{{ n('rq2.s0.rf.cost3') }}`, XGB `{{ n('rq2.s0.xgb.cost3') }}`, so với luôn cảnh báo `{{ n('rq2.s0.always.cost3') }}` và không bao giờ cảnh báo `{{ n('rq2.s0.never.cost3') }}`. Các kết quả chỉ áp dụng cho kịch bản mô phỏng đã tạo; so sánh “tốt hơn” cần đọc CI cặp tương ứng.

Berka là dòng tiền ra tài khoản ngân hàng, giao dịch thưa, không có phân loại chi tiêu; hạn mức là ngân sách đại diện chứ không phải chi tiêu hộ gia đình. Trên Berka mô hình cây có kết quả tốt hơn LR trong một số phép đo, trong khi active vẫn là LR theo quyết định 012. So sánh chuyển giao và độ phủ được báo cáo ở `docs/generated/external_validation.md`; không khái quát sang hộ gia đình.

## 5.3 Giới hạn và mối đe dọa tính hợp lệ

Kịch bản mô phỏng không đại diện mọi hành vi. Dữ liệu Berka thuộc tài khoản ngân hàng Séc lịch sử, giao dịch thưa và không phân loại. Quy trình AS-IS là giả thuyết tài liệu. Khoảng tin cậy, cỡ mẫu, dịch chuyển phân phối, giới hạn đo bằng TestClient và các kiểm tra chưa chạy ảnh hưởng cách diễn giải. Không có bằng chứng về cải thiện hành vi hay lợi ích kinh tế.

## 5.4 Nguồn lực và kế hoạch

Kế hoạch theo tuần được sinh từ Git log; thông tin thành viên, mức độ hoàn thành cá nhân và nhận xét GVHD để placeholder tới khi nhóm cung cấp dữ liệu đã xác nhận.
