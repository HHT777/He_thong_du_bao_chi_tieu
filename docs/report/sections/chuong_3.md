# Chương 3. Thiết kế và giải pháp

## 3.1 Kiến trúc và mô hình quyết định

Web gọi FastAPI router; router chuyển xử lý cho service; quy tắc thuần đặt trong `app/domain/`; SQLAlchemy lưu dữ liệu SQLite. Lõi khoa học `src/ngansach/` dùng để tạo đặc trưng, huấn luyện/đánh giá và dự báo. Mô hình active là LR; chính sách cảnh báo sản phẩm là theta theo các quyết định đã khóa. Xác suất vượt được trình bày như thông tin tham khảo, không thay thế chính sách active.

## 3.2 Giao diện và dữ liệu

Giao diện gồm tổng quan, giao dịch, cảnh báo, đóng kỳ/đối chiếu, truy vết và Lab. Ảnh minh họa gốc ở `docs/screenshots/`. ERD được sinh từ metadata SQLAlchemy; từ điển 10 bảng và mô tả cột ở `docs/report/generated/data_dictionary.md` và `docs/report/column_descriptions.yaml`.

## 3.3 Vận hành, chuyển giao và tích hợp

Vận hành tháng: mở kỳ → nhập giao dịch → chạy dự báo ở mốc → xem cảnh báo/ra quyết định → đóng kỳ → đối chiếu → truy vết. RACI tối thiểu: chủ ngân sách chịu trách nhiệm nhập liệu và quyết định; hệ thống thực hiện kiểm tra, tính dự báo và lưu dấu vết; vai trò triển khai/bảo trì cần được phân công khi bàn giao.

KPI có thể tính từ log/đối chiếu gồm tỷ lệ kỳ có dữ liệu đầy đủ, tỷ lệ forecast được tạo đúng mốc, số báo sai/bỏ sót và độ trễ xử lý; giá trị KPI trên dữ liệu mô phỏng phải gắn nhãn mô phỏng. Giám sát/log nên theo dõi lỗi API, tình trạng migration, độ trễ và lỗi sinh dự báo, không ghi mật khẩu/token. REST API và mô hình dự báo là tích hợp hiện thực; nhập CSV hoặc kết nối ngân hàng/ví là **đề xuất (chưa hiện thực)**.

Chuyển giao gồm README, `tasks.py`, `docs/api.md`, quyết định, quy trình migration và kiểm kê giới hạn. Docker đã có cấu hình nhưng build/run chưa được xác nhận thực tế trong môi trường phát triển. Cơ chế cô lập người dùng và trigger bất biến đã có; các nghĩa vụ pháp lý cụ thể chưa được đánh giá.

## 3.5 Luồng dữ liệu và thành phần dự báo

Yêu cầu dự báo đi qua chuỗi có thứ tự: xác định người dùng và kỳ; truy vấn giao dịch thỏa as-of; tổng hợp khoản đã biết; chọn phiên bản hạn mức; dựng đặc trưng; gọi mô hình active; tính khoảng dự báo và điều kiện cảnh báo; lưu kết quả để tra cứu. Mỗi bước giữ khóa kỳ và mốc để kết quả truy về dữ liệu đầu vào. Nếu thiếu dữ liệu cần thiết hoặc kỳ không thuộc người dùng, hệ thống không thay bằng giá trị mặc định dễ gây hiểu lầm.

Mô hình được đánh giá trong repo không đồng nghĩa sản phẩm tự học lại khi chạy. `active.json` mô tả mô hình, chính sách và giới hạn được chọn; metadata cùng artifact được nạp bởi service. Quyết định mới về mô hình cần qua thực nghiệm và quyết định có phiên bản. Điều này tách tính ổn định vận hành khỏi việc thử nghiệm giả thuyết nghiên cứu.

Khoảng dự báo mô tả bất định của tổng chi, trong khi cảnh báo là hành động phân loại dựa trên điều kiện sản phẩm. Không nên xem hai thứ là một: dải rộng có thể cho thấy bất định cao nhưng không tự tạo quyết định; cảnh báo dựa trên ngưỡng cấu hình và có giải thích. UI cho xem đường tích lũy, dải khoảng và bảng dữ liệu để đối chiếu biểu đồ.

## 3.6 Thiết kế dữ liệu và toàn vẹn

ERD nguồn nằm trong `docs/report/generated/erd.puml`; từ điển ghi kiểu, ràng buộc, mặc định, khả năng NULL và mô tả dựa trên mã. Mô hình dữ liệu phân biệt kỳ ngân sách, phiên bản hạn mức, giao dịch, revision, dự báo, cảnh báo, quyết định và các bản ghi liên quan đến đối chiếu/truy vết. Quan hệ người sở hữu được giữ để mọi truy vấn có thể ràng buộc theo user_id. Migration là nguồn triển khai schema; metadata ORM là nguồn tài liệu, do đó số bảng và cột được đối chiếu với SQLite thật.

Ba nhóm bản ghi chỉ-thêm-dòng bảo vệ lịch sử. Service từ chối thao tác không hợp lệ sớm để trả lỗi phù hợp; trigger SQLite là lớp bảo vệ cuối nếu có đường ghi trực tiếp ngoài service. Migration mới phải tạo đủ trigger và có thể chạy từ DB rỗng; schema được kiểm tra đúng revision trước khi ứng dụng phục vụ yêu cầu. Dữ liệu thô Berka, DB và khóa môi trường không được đưa vào commit.

## 3.7 Vận hành, chuyển giao và tích hợp

Đường chạy phát triển chuẩn là tạo venv, setup, rồi chạy tác vụ trong `scripts/tasks.py`. Lệnh `run` thực hiện Alembic upgrade trước Uvicorn và in DB đang migrate; khi schema không ở head nếu bỏ qua đường run, ứng dụng dừng với hướng dẫn rõ thay vì âm thầm gọi `create_all`. Máy sạch cần nguồn pip khả dụng khi setup, nhưng sau khi cài, luồng demo không cần gọi dịch vụ bên ngoài.

Chuyển giao gồm hướng dẫn PowerShell, `.env.example`, API, lệnh migration, quy trình test, tài liệu an ninh, sơ đồ và artifact kết quả. Chức năng demo chỉ hiển thị khi DEMO_MODE bật. Dữ liệu demo được đánh nhãn mô phỏng; nút khôi phục cần xác nhận và đưa trạng thái ban đầu trở lại. Người trình bày cần tách thao tác demo khỏi bằng chứng nghiên cứu để tránh nhầm seed minh họa với đại diện người dùng.

Tích hợp ngân hàng, ví, import CSV và thông báo ngoài ứng dụng chưa hiện thực. Một tích hợp tương lai cần xác định quyền truy cập, định dạng, xử lý trùng, thời điểm nhập, thu hồi đồng thuận, mã hóa và ứng phó sự cố. Những yêu cầu này chưa được kiểm chứng trong đồ án nên chỉ nằm trong roadmap.

## 3.8 Trách nhiệm, KPI và riêng tư

Ma trận trách nhiệm vận hành cần tách người dùng, người quản trị kỹ thuật và nhóm phát triển. Chủ ngân sách chịu trách nhiệm nhập/duyệt dữ liệu và quyết định; phần mềm hỗ trợ tính toán, lưu dấu vết, không ra lệnh thay người dùng. Người quản trị chịu trách nhiệm sao lưu, migration, khóa môi trường và giám sát lỗi. Đây là phân công đề xuất cho bàn giao, cần nhóm xác nhận trước khi áp dụng ở tổ chức thật.

KPI có thể theo dõi từ log gồm kỳ có dữ liệu đầy đủ, forecast được tạo đúng mốc, cảnh báo được phản hồi và lỗi sinh dự báo. Chỉ số báo sai/bỏ sót thuộc đánh giá sau khi có nhãn kết quả; không lấy số lượng API request làm bằng chứng giảm vượt hạn mức. KPI chạy trên demo hoặc dữ liệu mô phỏng phải gắn nhãn tương ứng. Chưa có số đo vận hành dài hạn hay đánh giá thay đổi hành vi.

Quyền riêng tư được hỗ trợ bằng cô lập người dùng, không đưa bí mật vào repo, giảm dữ liệu log và giới hạn endpoint demo theo cấu hình. Tuy vậy, chưa có đánh giá pháp lý hoặc phân tích tác động dữ liệu cá nhân. Trước khi triển khai thật cần xác định mục đích, thời hạn lưu, quy trình xóa/tải dữ liệu, quyền truy cập nội bộ và ứng phó sự cố.
