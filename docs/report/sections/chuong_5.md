# Chương 5. Đánh giá

## 5.1 Kiểm thử chức năng và phi chức năng

Bảng test UC được tạo từ `docs/report/test_cases.yaml` và JUnit tại `docs/generated/test_report.md`; trạng thái chưa chạy hoặc chưa tự động hóa không tính Pass. Kiểm thử phi chức năng gồm cô lập dữ liệu, bảo mật API, tính bất biến, responsive và thời gian endpoint. Phép đo hiệu năng hiện dùng TestClient trong tiến trình; chưa phải benchmark qua mạng.

## 5.2 Đánh giá mô hình và cảnh báo

Tại mốc ngày 20 của S0, bảng dưới đây lấy WAPE trực tiếp từ `reproduction.json`; chi phí k=3 cùng nguồn. Các kết quả **chỉ áp dụng cho các kịch bản đã tạo**. Không diễn giải một chênh lệch điểm là ưu thế nếu CI cặp tương ứng còn chứa 0.

| Mô hình hoặc chính sách | WAPE ngày 20 | Chi phí k=3 | Nguồn trong `reproduction.json` |
|---|---:|---:|---|
| LR | `{{ n('rq1.s0.lr.wape20') }}` | `{{ n('rq2.s0.lr.cost3') }}` | `/wape/lr/2`; `/alerts/3/lr/cost` |
| RF | `{{ n('rq1.s0.rf.wape20') }}` | `{{ n('rq2.s0.rf.cost3') }}` | `/wape/rf/2`; `/alerts/3/rf/cost` |
| XGBoost | `{{ n('rq1.s0.xgb.wape20') }}` | `{{ n('rq2.s0.xgb.cost3') }}` | `/wape/xgb/2`; `/alerts/3/xgb/cost` |
| Luôn cảnh báo | — | `{{ n('rq2.s0.always.cost3') }}` | `/alerts/3/always/cost` |
| Không bao giờ cảnh báo | — | `{{ n('rq2.s0.never.cost3') }}` | `/alerts/3/never/cost` |

Trong E4, bảng nhiều seed tại σ=0,12 được sinh trực tiếp từ JSON và báo trung bình ± độ lệch chuẩn; các giá trị không được gộp từ nhiều mức σ.

Kết quả Berka được phân tích riêng ở mục 5.6 vì đó là phép kiểm tra chuyển giao trên một loại dữ liệu khác, không gộp với các kịch bản mô phỏng.

## 5.3 Giới hạn và mối đe dọa tính hợp lệ

Kịch bản mô phỏng không đại diện mọi hành vi. Dữ liệu Berka thuộc tài khoản ngân hàng Séc lịch sử, giao dịch thưa và không phân loại. Quy trình AS-IS là giả thuyết tài liệu. Khoảng tin cậy, cỡ mẫu, dịch chuyển phân phối, giới hạn đo bằng TestClient và các kiểm tra chưa chạy ảnh hưởng cách diễn giải. Không có bằng chứng về cải thiện hành vi hay lợi ích kinh tế.

## 5.4 Nguồn lực và kế hoạch

Kế hoạch theo tuần được sinh từ Git log; thông tin thành viên, mức độ hoàn thành cá nhân và nhận xét GVHD để placeholder tới khi nhóm cung cấp dữ liệu đã xác nhận.

## 5.5 Thiết kế và phạm vi kiểm thử

Test nhanh kiểm tra quy tắc domain, lược đồ, API, xác thực, cô lập người dùng, frontend helper và truy vết. Test e2e phụ thuộc Chromium; nếu thăm dò thật không mở được trình duyệt, kết quả được ghi “chưa chạy” cùng lý do. Test chưa chạy không được tính Pass. Danh mục UC và test_ref ở phụ lục được đối chiếu với node id pytest/e2e.

Kiểm thử cơ sở dữ liệu xác nhận trigger chặn UPDATE/DELETE ở ba nhóm bảng chỉ-thêm-dòng qua SQL trực tiếp, đồng thời đảm bảo INSERT hợp lệ. Test migration tạo DB SQLite tạm, nâng cấp, xem `sqlite_master` và schema, rồi kiểm tra downgrade/upgrade. Test nghiệp vụ dùng ngày giao dịch và ngày nhập để chứng minh không rò rỉ tương lai. Test API bao phủ quyền sở hữu, lỗi xác thực, idempotency và lịch sử revision/decision.

Kiểm thử giao diện đánh giá bàn phím, thông báo lỗi, trạng thái demo, màn hình chính và responsive. Đây là kiểm tra chức năng trong trình duyệt cục bộ; chưa tương đương đánh giá khả năng tiếp cận có người dùng, ma trận thiết bị hay đo mạng thật. Hiệu năng dùng TestClient và được mô tả là thời gian trong tiến trình, không gọi là benchmark production.

## 5.6 Kết quả nghiên cứu và cách diễn giải

Trong E1, A1 không cải thiện LR so với A0 qua seed; XGB A2 có WAPE trung bình thấp hơn nhưng kiểm định dấu qua seed không ủng hộ kết luận vững. Vì vậy không diễn giải một seed hoặc một CI có điều kiện như bằng chứng phổ quát. A2 vẫn dùng trung bình chi gần đây làm mẫu số, nên không loại bỏ hoàn toàn thông tin hạn mức.

E4 hoàn tất lưới theo cấu hình và cho thấy hành vi phụ thuộc kịch bản: S1 có bằng chứng cây cải thiện WAPE; các kịch bản còn lại không cho ưu thế ổn định chung. Quyết định chọn mô hình dựa trên chi phí cảnh báo tại mức k đã định trước trên toàn lưới và ưu tiên mô hình đơn giản trong biên sai số chuẩn; chính sách theta được giữ vì xác suất không thỏa đầy đủ điều kiện CI đã khóa. Số lần thắng trên ô lưới là mô tả, không thay CI hộ hoặc kiểm định seed.

Ở E3, độ phủ nhìn chung gần mức danh nghĩa nhưng có thiếu phủ ở nhóm dự báo cao tại mốc cuối. Phân tích thập phân vị gợi ý sai số dị phương cùng bất định do cỡ nhóm; đây là chẩn đoán, không chứng minh một nguyên nhân duy nhất. Biến thể conformal chuẩn hóa vượt tiêu chí E6 đã định trước và được ghi trong cấu hình active, nhưng không bảo đảm độ phủ hình thức sau fit thang sai số/hiệu chuẩn và refit. E7 tiếp tục đo ngoài S0, không thay mô hình hay chính sách.

Trên Berka, đánh giá theo năm lịch là phép chuyển giao sang dòng tiền ra tài khoản ngân hàng, không phải kiểm định chi tiêu hộ. Kết quả cây tốt hơn LR trên một số phép đo là giới hạn đã biết và không làm thay đổi model active theo quyết định 012. Tiêu chí T2 so với T1 LR cần được đọc cùng chất lượng baseline T1; một so sánh tương đối với baseline yếu có thể lỏng. Số liệu theo margin, CI tài khoản và mô tả phân phối nằm ở `docs/generated/external_validation.md` cùng JSON nguồn.

## 5.7 Giá trị sử dụng, rủi ro và hiệu lực

Giá trị hiện có là nguyên mẫu có khả năng lưu lịch sử, đưa dự báo theo mốc vào luồng theo dõi và cho phép truy vết. Chưa có nghiên cứu người dùng chứng minh người dùng hiểu cảnh báo, phản hồi nhanh hơn hay giảm chi vượt. Chưa có thử nghiệm thực địa, đánh giá kinh tế, phân tích sai lệch nhân khẩu hoặc cam kết dịch vụ. Những tuyên bố này cần thiết kế đánh giá riêng.

Mối đe dọa đến tính hợp lệ gồm quy tắc bộ sinh mô phỏng, số seed hữu hạn, phiên bản thư viện, lựa chọn kịch bản, dịch chuyển giữa năm Berka, giao dịch thưa, quyết định về sàn và đặc trưng. Tái lập mã không loại bỏ giới hạn tính đại diện. Lưới seed giảm lệ thuộc một lần chạy nhưng không biến các kịch bản thành mẫu ngẫu nhiên của toàn bộ đời sống.

Về vận hành, các giới hạn chưa xác nhận gồm Docker daemon, pip-audit, job CI ngoài runner và nhiều worker. Bộ đếm đăng nhập theo tiến trình chưa dùng kho chia sẻ. Một số tài liệu tham khảo và metadata nhóm còn cần xác nhận; nguồn chưa xác minh không được đưa vào danh mục chính thức. Đây là việc tồn đọng cần giải quyết trước khi nộp.
