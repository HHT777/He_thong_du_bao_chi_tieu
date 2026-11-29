# NHIỆM VỤ: HOÀN THIỆN BÁO CÁO ĐỒ ÁN HỆ THỐNG THÔNG TIN THEO TIÊU CHUẨN 10/10

## 1. Vai trò và mục tiêu

Hãy đóng vai đồng thời là:

- Giảng viên chuyên ngành Hệ thống thông tin có kinh nghiệm chấm đồ án đại học.
- Chuyên gia phân tích và thiết kế hệ thống thông tin (Business Analyst, System Analyst).
- Kiến trúc sư phần mềm (Software Architect).
- Chuyên gia nghiên cứu khoa học, phân tích dữ liệu và Machine Learning.
- Chuyên gia biên tập báo cáo học thuật.

Nhiệm vụ của bạn là rà soát, chỉnh sửa và hoàn thiện toàn bộ nội dung báo cáo `Bao_cao_tieu_luan.docx` của đề tài:

**Hệ thống quản lý ngân sách có cảnh báo sớm nguy cơ vượt hạn mức.**

Mục tiêu là tạo ra báo cáo đồ án có chất lượng hướng tới 10/10 về nội dung, tính khoa học, tính thực tiễn, phân tích nghiệp vụ, thiết kế hệ thống và khả năng bảo vệ trước giảng viên.

Không chỉnh sửa trang bìa, thông tin sinh viên, thông tin giảng viên và các thông tin hành chính chưa được cung cấp.

Toàn bộ nội dung báo cáo phải được trình bày bằng tiếng Việt học thuật, tự nhiên, rõ ràng và nhất quán.

## 2. Nguyên tắc bắt buộc

- Đọc toàn bộ mã nguồn, cấu hình, tài liệu nghiệp vụ, tài liệu nghiên cứu, kết quả thực nghiệm, nhật ký kiểm thử và mẫu báo cáo của giảng viên trước khi chỉnh sửa.
- Không chỉ dựa trên báo cáo Word hiện tại để suy diễn về hệ thống.
- Ưu tiên mẫu báo cáo và yêu cầu của giảng viên nếu có xung đột với đề xuất trong prompt này.
- Phân biệt rõ chức năng đã hiện thực, chức năng đã kiểm thử, chức năng chưa xác nhận và chức năng đề xuất.
- Không tự tạo số liệu thực nghiệm, kết quả kiểm thử, khảo sát, phỏng vấn hoặc tài liệu tham khảo.
- Không thay đổi kết quả nghiên cứu nhằm làm đẹp báo cáo.
- Không tự ý thay đổi mô hình active, chính sách cảnh báo, ngưỡng, seed hoặc các quyết định nghiên cứu đã khóa.
- Không sửa logic nghiệp vụ hoặc kiến trúc sản phẩm chỉ để phù hợp với nội dung báo cáo.
- Mọi nhận định quan trọng phải có bằng chứng từ mã nguồn, cấu hình, test, artifact hoặc tài liệu có thể kiểm chứng.
- Giữ nguyên khả năng tái lập của dự án.
- Ưu tiên sửa các tệp nguồn sinh báo cáo thay vì chỉ chỉnh sửa DOCX đầu ra, tránh lỗi xuất hiện trở lại khi tái tạo báo cáo.
- Nội dung chính phải tuân thủ giới hạn 15–25 trang theo yêu cầu được ghi nhận trong báo cáo hiện tại; phụ lục trình bày riêng theo mẫu giảng viên.
- Không sử dụng việc tăng số trang làm thước đo chất lượng báo cáo.

## 3. Kiểm tra toàn bộ dự án trước khi chỉnh sửa

Kiểm kê và đối chiếu các nguồn sau nếu tồn tại:

- `README.md`
- `pyproject.toml`
- `docs/rules/BR.md`
- `docs/rules/UC.md`
- `docs/traceability.md`
- `docs/decisions/`
- `docs/audit/`
- `docs/report/`
- `docs/generated/`
- `docs/screenshots/`
- `docs/security.md`
- `docs/api.md`
- `app/`
- `src/ngansach/`
- `artifacts/`
- `tests/`
- `scripts/`
- Các migration Alembic.
- Các tệp cấu hình mô hình và chính sách cảnh báo.
- Các tệp nguồn dùng để tạo báo cáo Word, bảng biểu và sơ đồ.

Lập bảng kiểm tra nội bộ gồm:

| Nội dung báo cáo | Nguồn kiểm chứng | Vấn đề phát hiện | Hướng chỉnh sửa | Trạng thái |
| ---------------- | ---------------- | ---------------- | --------------- | ---------- |

Sau khi hoàn thành kiểm kê, trực tiếp triển khai chỉnh sửa. Không dừng lại ở việc đưa ra kế hoạch hoặc nhận xét.

## 4. Các vấn đề đã phát hiện trong báo cáo hiện tại

Bắt buộc xử lý những vấn đề sau:

| ID     | Vấn đề                                                                 | Yêu cầu chỉnh sửa                                                                            |
| ------ | ---------------------------------------------------------------------- | -------------------------------------------------------------------------------------------- |
| FIX-01 | Nội dung còn lặp lại giữa các mục trong Chương 1                       | Gộp các mục trùng lặp, tổ chức lại theo trình tự phân tích nghiệp vụ                         |
| FIX-02 | Chương 3 thiếu số mục 3.4                                              | Kiểm tra và đánh số lại toàn bộ đề mục                                                       |
| FIX-03 | Báo cáo mang nặng phong cách tài liệu kỹ thuật nội bộ                  | Chuyển sang văn phong báo cáo học thuật                                                      |
| FIX-04 | Nhiều đoạn chỉ dẫn đến đường dẫn mã nguồn mà không giải thích nội dung | Trình bày nội dung cốt lõi trực tiếp trong báo cáo                                           |
| FIX-05 | Mục 5.2 còn biểu thức template chưa render                             | Trích xuất số liệu thật từ artifact và thay thế chính xác                                    |
| FIX-06 | Thiếu bảng tổng hợp kết quả nghiên cứu                                 | Bổ sung bảng, biểu đồ và phân tích dựa trên kết quả đã chạy                                  |
| FIX-07 | Từ điển dữ liệu bị lỗi encoding tiếng Việt                             | Sửa lỗi Unicode tại nguồn và kiểm tra lại DOCX                                               |
| FIX-08 | Ký hiệu Markdown và HTML xuất hiện trong Word                          | Render đúng định dạng, loại bỏ ký hiệu thô không cần thiết                                   |
| FIX-09 | Caption bảng có tên chung chung như “Trường”, “Tên”, “Method”          | Đặt tên bảng theo đúng nội dung                                                              |
| FIX-10 | Sơ đồ Use Case quá dài, caption bị chuyển sang trang khác              | Thiết kế lại bố cục và kích thước phù hợp                                                    |
| FIX-11 | Sơ đồ lớp và module bị cắt ở mép trang                                 | Tách thành các sơ đồ hợp lý, bảo đảm đọc được                                                |
| FIX-12 | Một số sơ đồ tuần tự có chữ quá nhỏ                                    | Tái kết xuất hình ảnh có độ phân giải và bố cục phù hợp                                      |
| FIX-13 | DFD mức 0 chưa rõ quy ước mô hình hóa                                  | Kiểm tra và xây dựng lại sơ đồ ngữ cảnh, DFD mức 0 và mức 1 phù hợp                          |
| FIX-14 | BPMN-style TO-BE quá đơn giản                                          | Bổ sung các nhánh quyết định, luồng ngoại lệ và trách nhiệm nghiệp vụ dựa trên hệ thống thật |
| FIX-15 | Thiếu minh chứng giao diện trong phần hiện thực                        | Bổ sung ảnh chụp giao diện thực tế có chú thích                                              |
| FIX-16 | Kết quả E2E chưa đầy đủ do lỗi môi trường                              | Kiểm tra và chạy lại nếu môi trường cho phép                                                 |
| FIX-17 | Nhật ký lỗi dài và đường dẫn máy cá nhân xuất hiện trong bảng kiểm thử | Tóm tắt lỗi trong thân báo cáo, chuyển log chi tiết sang phụ lục                             |
| FIX-18 | Tài liệu tham khảo còn trạng thái verified: false                      | Xác minh nguồn và chuẩn hóa trích dẫn                                                        |
| FIX-19 | Mục lục, danh mục hình và danh mục bảng chưa hoàn thiện                | Tạo và cập nhật trường Word chính xác                                                        |
| FIX-20 | Phần Discussion và Limitations lặp lại nhiều lần                       | Tập trung phân tích và loại bỏ nội dung dư thừa                                              |
| FIX-21 | Thiếu liên kết trực quan giữa yêu cầu, thiết kế, hiện thực và kiểm thử | Bổ sung ma trận truy vết                                                                     |
| FIX-22 | Phần đánh giá giá trị nghiệp vụ chưa đủ sâu                            | Phân tích lợi ích, rủi ro, KPI và tiêu chí đánh giá hệ thống                                 |
| FIX-23 | Kế hoạch theo tuần đang sao chép trực tiếp danh sách Git commit        | Tổng hợp theo nhóm công việc và sản phẩm bàn giao, không suy diễn đóng góp cá nhân           |
| FIX-24 | Từ điển dữ liệu chứa địa chỉ bộ nhớ của callable mặc định              | Chuyển thành biểu diễn có ý nghĩa và ổn định như utc_now() hoặc dict() sau khi kiểm tra mã   |

## 5. Hoàn thiện phần Mở đầu

Viết lại phần Mở đầu theo hướng làm rõ bài toán Hệ thống thông tin thay vì chỉ giới thiệu ứng dụng và mô hình dự báo.

Nội dung phải bao gồm:

### 5.1. Bối cảnh và lý do chọn đề tài

- Bối cảnh quản lý ngân sách cá nhân.
- Hạn chế của quy trình theo dõi chi tiêu thủ công.
- Sự khác biệt giữa phát hiện vượt ngân sách và cảnh báo sớm nguy cơ vượt ngân sách.
- Vai trò của dữ liệu, dự báo và hệ thống hỗ trợ ra quyết định.
- Lý do cần kết hợp quản lý giao dịch, dự báo, cảnh báo và truy vết.

Không biến giả thuyết về quy trình hiện tại thành kết quả khảo sát đã được xác thực.

### 5.2. Mục tiêu nghiên cứu

Phân biệt:

- Mục tiêu tổng quát.
- Mục tiêu nghiệp vụ.
- Mục tiêu xây dựng hệ thống.
- Mục tiêu nghiên cứu và đánh giá mô hình.
- Mục tiêu theo chuẩn đầu ra LO1, LO2 và LO3.

Bổ sung bảng ánh xạ giữa chuẩn đầu ra, nội dung thực hiện và minh chứng đạt được.

### 5.3. Đối tượng và phạm vi nghiên cứu

Làm rõ:

- Đối tượng sử dụng hệ thống.
- Đối tượng nghiên cứu.
- Phạm vi chức năng.
- Phạm vi dữ liệu.
- Phạm vi đánh giá.
- Các nội dung nằm ngoài phạm vi đề tài.

### 5.4. Phương pháp thực hiện

Trình bày quy trình tổng thể từ phân tích yêu cầu, thiết kế, xây dựng, thực nghiệm, kiểm thử đến đánh giá.

Bổ sung sơ đồ quy trình thực hiện đồ án.

### 5.5. Đóng góp của đề tài

Phân biệt đóng góp về nghiệp vụ, kỹ thuật và nghiên cứu.

Không tuyên bố đề xuất thuật toán mới nếu dự án không thực hiện điều đó.

## 6. Hoàn thiện Chương 1 – Phân tích yêu cầu hệ thống

Đây là chương đặc biệt quan trọng đối với đồ án ngành Hệ thống thông tin.

### 6.1. Phân tích bài toán nghiệp vụ

Trình bày rõ:

- Bài toán cần giải quyết.
- Đối tượng sử dụng.
- Nhu cầu thông tin.
- Các quyết định cần được hỗ trợ.
- Các vấn đề phát sinh trong quy trình hiện tại.
- Yêu cầu đối với quy trình đề xuất.

Phân biệt nguyên nhân, vấn đề và hậu quả nghiệp vụ.

### 6.2. Phân tích hiện trạng AS-IS

Xây dựng sơ đồ AS-IS dựa trên tài liệu hiện có và ghi rõ các giả định chưa được khảo sát.

Bổ sung bảng:

| Hoạt động hiện tại | Hạn chế | Nguyên nhân giả định | Hậu quả tiềm ẩn | Nhu cầu cải thiện |
| ------------------ | ------- | -------------------- | --------------- | ----------------- |

### 6.3. Phân tích quy trình TO-BE

Mô tả đầy đủ vòng đời ngân sách:

Mở kỳ → Thiết lập hạn mức → Ghi nhận giao dịch → Theo dõi chi tiêu → Dự báo → Cảnh báo → Ra quyết định → Đóng kỳ → Đối chiếu → Truy vết.

Xử lý rõ các luồng phụ và ngoại lệ theo quy tắc nghiệp vụ thực tế.

Bổ sung bảng so sánh AS-IS và TO-BE theo các tiêu chí:

- Ghi nhận dữ liệu.
- Theo dõi ngân sách.
- Phát hiện nguy cơ.
- Hỗ trợ ra quyết định.
- Lưu trữ lịch sử.
- Kiểm soát dữ liệu.
- Khả năng truy vết.

Các lợi ích chưa đo phải được ghi là lợi ích kỳ vọng.

### 6.4. Phân tích các bên liên quan

Xác định stakeholder thực tế của dự án.

Phân biệt tác nhân trực tiếp sử dụng hệ thống với các vai trò triển khai, bảo trì và quản lý dự án.

Không tạo thêm vai trò Administrator, Financial Advisor hoặc các tác nhân khác nếu hệ thống không có.

### 6.5. Yêu cầu chức năng

Xây dựng bảng yêu cầu chức năng có mã định danh thống nhất với UC01–UC10 và bổ sung các yêu cầu nền tảng như xác thực nếu có mã nguồn tương ứng.

| Mã yêu cầu | Tên yêu cầu | Mô tả | Tác nhân | Độ ưu tiên | Use Case liên quan |
| ---------- | ----------- | ----- | -------- | ---------- | ------------------ |

### 6.6. Yêu cầu phi chức năng

Phân tích các nhóm yêu cầu:

- Bảo mật.
- Hiệu năng.
- Tính toàn vẹn dữ liệu.
- Tính khả dụng.
- Khả năng sử dụng.
- Khả năng bảo trì.
- Khả năng mở rộng.
- Khả năng tái lập.
- Khả năng tương thích.

Mỗi yêu cầu cần có tiêu chí kiểm chứng hoặc ghi rõ chưa được đo.

Không tự đặt số liệu SLA hay thời gian phản hồi đã đạt nếu chưa có bằng chứng.

### 6.7. Quy tắc nghiệp vụ

Trình bày đầy đủ BR01–BR19 dựa trên nguồn thực tế.

| Mã BR | Tên quy tắc | Nội dung | Điều kiện | Kết quả xử lý | UC liên quan |
| ----- | ----------- | -------- | --------- | ------------- | ------------ |

Phân tích sâu các quy tắc phức tạp:

- Phiên bản hạn mức.
- Giao dịch nhập muộn.
- Điều kiện dữ liệu as-of.
- Phát hiện giao dịch nghi trùng.
- Sửa và xóa mềm giao dịch.
- Dự báo theo mốc.
- Phát sinh cảnh báo.
- Điều kiện phát lại cảnh báo.
- Quyết định của người dùng.
- Đóng kỳ và đối chiếu.
- Cô lập dữ liệu giữa người dùng.

Đưa những quy tắc quan trọng vào nội dung chính; chi tiết đầy đủ có thể nằm ở phụ lục.

## 7. Hoàn thiện Chương 2 – Mô hình hóa hệ thống

### 7.1. Use Case Diagram

Thiết kế lại sơ đồ Use Case hiện tại.

Yêu cầu:

- Có ranh giới hệ thống rõ ràng.
- Tác nhân đúng với hiện thực.
- Use Case có tên thể hiện mục tiêu nghiệp vụ.
- Quan hệ include/extend đúng ngữ nghĩa nếu thực sự tồn tại.
- Không chồng chéo đường nối.
- Không bị cắt hình.
- Không tách caption khỏi hình.
- Không trộn chức năng demo vào nghiệp vụ thông thường.

Bổ sung bảng danh sách Use Case và mô tả ngắn gọn.

### 7.2. Đặc tả Use Case

Chuẩn hóa UC01–UC10 theo cùng một mẫu:

- Mã Use Case.
- Tên Use Case.
- Mục tiêu.
- Tác nhân.
- Trigger.
- Tiền điều kiện.
- Hậu điều kiện.
- Luồng chính.
- Luồng thay thế.
- Luồng ngoại lệ.
- Quy tắc nghiệp vụ liên quan.
- Yêu cầu chức năng liên quan.

Luồng chính cần được đánh số từng bước và mô tả tương tác giữa tác nhân với hệ thống.

Không chỉ viết một dòng gồm các thao tác nối bằng mũi tên.

### 7.3. Activity Diagram

Ưu tiên các nghiệp vụ quan trọng:

- Thiết lập và điều chỉnh hạn mức.
- Ghi nhận giao dịch.
- Xử lý giao dịch nghi trùng.
- Dự báo ngân sách.
- Phát sinh cảnh báo.
- Xử lý cảnh báo.
- Đóng kỳ và đối chiếu.

Sử dụng swimlane, decision node, merge node, điều kiện nhánh và điểm bắt đầu/kết thúc đúng ngữ nghĩa.

### 7.4. Sequence Diagram

Bổ sung hoặc chỉnh sửa sơ đồ cho những luồng nghiệp vụ trọng yếu.

Thể hiện chính xác các thành phần thực tế:

Giao diện → Router → Service → Domain hoặc mô hình dự báo → Cơ sở dữ liệu.

Tên lời gọi phải đối chiếu với các hàm có thật.

Sử dụng alt, opt hoặc loop khi phù hợp.

Không mô hình hóa các lời gọi hoặc class không tồn tại.

### 7.5. State Machine Diagram

Bổ sung sơ đồ trạng thái cho các đối tượng có vòng đời nghiệp vụ rõ ràng:

- Kỳ ngân sách.
- Cảnh báo.
- Trạng thái rà soát giao dịch.

Đối chiếu trạng thái và điều kiện chuyển trạng thái với mã nguồn.

Không tự đặt thêm trạng thái.

### 7.6. Domain Model và Class Diagram

Phân biệt rõ:

- Domain Model ở mức khái niệm nghiệp vụ.
- Class Diagram ở mức thiết kế và hiện thực.
- Package/Component Diagram ở mức tổ chức module.
- ERD ở mức dữ liệu.

Không biến router hoặc service chứa hàm thành class giả.

Thể hiện thuộc tính, phương thức thực sự tồn tại, quan hệ và multiplicity phù hợp.

Nếu sơ đồ quá lớn, chia thành các nhóm nghiệp vụ thay vì thu nhỏ toàn bộ sơ đồ.

### 7.7. DFD và BPMN

Xây dựng hệ thống sơ đồ nhất quán:

- Sơ đồ ngữ cảnh.
- DFD mức 0.
- DFD mức 1 cho nghiệp vụ dự báo và cảnh báo.
- BPMN AS-IS.
- BPMN TO-BE.

Tuân thủ quy ước ký pháp được giảng viên yêu cầu.

Sơ đồ ngữ cảnh cần thể hiện hệ thống như một tiến trình tổng thể và các tác nhân bên ngoài. Kho dữ liệu nội bộ phải được đặt ở cấp phân rã phù hợp.

Kiểm tra tính cân bằng giữa các mức DFD.

BPMN cần thể hiện trách nhiệm, sự kiện, gateway, các nhánh nghiệp vụ và luồng ngoại lệ phù hợp.

Nếu sơ đồ chỉ sử dụng ký pháp tương tự BPMN, không tuyên bố tuân thủ đầy đủ tiêu chuẩn BPMN.

## 8. Hoàn thiện Chương 3 – Thiết kế và giải pháp

### 8.1. Kiến trúc tổng thể

Trình bày kiến trúc thực tế của hệ thống:

- Presentation Layer.
- API Layer.
- Service Layer.
- Domain Layer.
- Data Access/Persistence.
- Thành phần nghiên cứu và dự báo.

Bổ sung sơ đồ kiến trúc tổng thể.

Phân tích trách nhiệm của từng tầng, luồng dữ liệu và sự phụ thuộc giữa các thành phần.

Giải thích lý do lựa chọn kiến trúc hiện tại và các giới hạn của nó.

### 8.2. Lựa chọn công nghệ

Bổ sung bảng:

| Công nghệ | Vai trò | Lý do lựa chọn | Ưu điểm | Hạn chế |
| --------- | ------- | -------------- | ------- | ------- |

Phân tích Python, FastAPI, SQLAlchemy, Alembic, SQLite, JavaScript và các công nghệ thực sự được sử dụng.

Không chỉ liệt kê tên công nghệ.

### 8.3. Thiết kế cơ sở dữ liệu

Bổ sung ERD hoàn chỉnh, dễ đọc và đúng với migration thực tế.

Phân tích:

- Danh sách các bảng.
- Khóa chính, khóa ngoại.
- Cardinality.
- Ràng buộc toàn vẹn.
- Ràng buộc UNIQUE và CHECK.
- Index.
- Trigger.
- Dữ liệu có phiên bản.
- Cơ chế append-only.
- Tính bất biến của lịch sử.
- Cơ chế cô lập dữ liệu.

Đánh giá mức độ chuẩn hóa cơ sở dữ liệu dựa trên cấu trúc và phụ thuộc hàm có thể xác định. Không tuyên bố đạt 3NF nếu chưa chứng minh.

Sửa toàn bộ lỗi tiếng Việt trong Data Dictionary.

Đưa ERD và các bảng trọng yếu vào nội dung chính; từ điển dữ liệu chi tiết chuyển sang phụ lục.

### 8.4. Thiết kế hệ thống dự báo

Đây là thành phần tạo sự khác biệt của đề tài.

Trình bày rõ:

- Bài toán dự báo tổng chi cuối kỳ.
- Biến mục tiêu.
- Dữ liệu đầu vào.
- Các nhóm đặc trưng.
- Các mốc dự báo thực tế.
- Điều kiện as-of.
- Quy trình chia tập dữ liệu theo thời gian.
- Phương pháp ngăn rò rỉ dữ liệu.
- Các phương pháp dự báo được so sánh.
- Quy trình huấn luyện.
- Quy trình lựa chọn mô hình.
- Khoảng dự báo.
- Giới hạn và điều kiện sử dụng mô hình.

Bổ sung sơ đồ pipeline dự báo.

Các công thức phải được trình bày bằng phương trình toán học, có giải thích ký hiệu và đơn vị.

Giải thích LR là mô hình nào dựa trên implementation thực tế, không tự diễn giải chữ viết tắt.

### 8.5. Thiết kế cơ chế cảnh báo sớm

Làm rõ sự khác biệt giữa:

- Tổng chi hiện tại.
- Tổng chi dự báo.
- Hạn mức ngân sách.
- Xác suất vượt hạn mức.
- Khoảng dự báo.
- Ngưỡng cảnh báo.
- Cảnh báo thực tế được phát sinh.
- Quyết định của người dùng.

Trình bày công thức và điều kiện cảnh báo theo đúng chính sách active.

Giải thích lý do lựa chọn chính sách theta và vai trò tham khảo của xác suất vượt hạn mức.

Bổ sung bảng tình huống nghiệp vụ và kết quả xử lý.

Các ví dụ số liệu giả định chỉ được sử dụng để minh họa và phải ghi rõ là ví dụ.

### 8.6. Thiết kế hệ thống hỗ trợ ra quyết định

Phân tích hệ thống theo chuỗi:

Data → Information → Forecast → Alert → Decision → Reconciliation → Feedback.

Làm rõ cách chuyển dữ liệu giao dịch thành thông tin hỗ trợ quyết định.

Phân tích vai trò dashboard, cảnh báo, giải thích dự báo và lịch sử quyết định.

Đánh giá đề tài dưới góc độ Decision Support System (DSS), không chỉ dưới góc độ một ứng dụng CRUD.

### 8.7. Thiết kế bảo mật

Trình bày các biện pháp thực sự được hiện thực:

- Xác thực.
- Quản lý token.
- Băm mật khẩu.
- Kiểm soát quyền truy cập.
- Cô lập dữ liệu.
- Kiểm tra dữ liệu đầu vào.
- Xử lý lỗi.
- Giới hạn request.
- Giới hạn đăng nhập.
- Quản lý biến môi trường.
- Bảo vệ lịch sử nghiệp vụ.

Bổ sung bảng rủi ro bảo mật, biện pháp kiểm soát, minh chứng kiểm thử và giới hạn còn tồn tại.

Không tuyên bố hệ thống an toàn tuyệt đối.

### 8.8. Vận hành, chuyển giao và tích hợp

Hoàn thiện nội dung theo chuẩn đầu ra môn học.

Trình bày:

- Quy trình triển khai.
- Quy trình vận hành thường xuyên.
- Quy trình xử lý lỗi.
- Sao lưu và khôi phục dữ liệu.
- Giám sát hệ thống.
- Quản lý phiên bản.
- Bảo trì và nâng cấp.
- Quy trình bàn giao.
- Khả năng tích hợp hệ thống bên ngoài.

Bổ sung ma trận RACI phù hợp với bối cảnh vận hành đề xuất.

Bổ sung bảng KPI gồm tên chỉ số, công thức, nguồn dữ liệu, tần suất đo và ý nghĩa.

Phân biệt KPI đã đo và KPI đề xuất.

## 9. Hoàn thiện Chương 4 – Hiện thực hệ thống

Không biến chương này thành danh sách thư mục hoặc hướng dẫn cài đặt đơn thuần.

### 9.1. Môi trường và công nghệ phát triển

Trình bày phiên bản thư viện, công cụ và cấu hình đã được kiểm chứng.

### 9.2. Tổ chức mã nguồn

Mô tả cấu trúc theo nhóm trách nhiệm, kèm sơ đồ hoặc cây thư mục rút gọn.

Chỉ đưa đoạn mã ngắn thực sự cần thiết để giải thích logic đặc biệt.

Không sao chép toàn bộ mã nguồn vào nội dung chính.

### 9.3. Hiện thực các chức năng chính

Bổ sung hình ảnh giao diện thật của hệ thống nếu có thể chạy hoặc đã có ảnh chụp được kiểm chứng:

- Đăng nhập và đăng ký.
- Dashboard tổng quan.
- Quản lý kỳ ngân sách.
- Thiết lập hạn mức.
- Quản lý giao dịch.
- Quản lý nhóm chi.
- Dự báo tổng chi.
- Hiển thị khoảng dự báo.
- Cảnh báo vượt hạn mức.
- Xử lý cảnh báo.
- Đóng kỳ và đối chiếu.
- Lịch sử thay đổi và truy vết.
- Lab nghiên cứu nếu phù hợp.

Đối với mỗi chức năng quan trọng, trình bày:

1. Mục đích nghiệp vụ.
2. Dữ liệu đầu vào.
3. Quy trình xử lý.
4. Kết quả đầu ra.
5. Hình ảnh minh họa thực tế.
6. Quy tắc nghiệp vụ được áp dụng.

Không tạo ảnh giao diện giả rồi mô tả là ảnh sản phẩm thật.

### 9.4. Minh họa một kịch bản sử dụng xuyên suốt

Xây dựng một kịch bản demo có thể tái lập từ dữ liệu thử nghiệm hiện có:

- Tạo kỳ ngân sách.
- Thiết lập hạn mức.
- Ghi nhận các giao dịch.
- Chạy dự báo tại mốc.
- Phát sinh cảnh báo nếu đủ điều kiện.
- Người dùng xử lý cảnh báo.
- Đóng kỳ.
- Đối chiếu kết quả.
- Xem lịch sử quyết định.

Sử dụng kịch bản để chứng minh sự kết nối giữa các chức năng.

### 9.5. Triển khai và đóng gói

Mô tả môi trường triển khai, migration, cấu hình, CI/CD nếu có, Docker và khả năng chạy trên máy sạch.

Nếu Docker chưa được chạy thành công, giữ đúng trạng thái chưa xác nhận.

Không đánh đồng việc có Dockerfile với việc đã triển khai Docker thành công.

## 10. Hoàn thiện Chương 5 – Kiểm thử, thực nghiệm và đánh giá

Đây là chương cần sửa nghiêm túc nhất.

### 10.1. Phương pháp kiểm thử

Phân loại:

- Unit Testing.
- Integration Testing.
- API Testing.
- End-to-End Testing.
- Security Testing.
- Database Testing.
- Performance Testing.
- User Acceptance Testing nếu thực sự có.

Trình bày mục tiêu, phạm vi, môi trường và phương pháp cho từng nhóm.

### 10.2. Kết quả kiểm thử

Đọc trực tiếp kết quả pytest, JUnit XML, Playwright và các artifact kiểm thử.

Tổng hợp bảng:

| Nhóm kiểm thử | Tổng số | Pass | Fail | Skipped | Chưa chạy |
| ------------- | ------: | ---: | ---: | ------: | --------: |

Không cộng trùng test giữa các nhóm.

Không đồng nhất số lượng test tự động với số lượng yêu cầu nghiệp vụ đã được đáp ứng.

Chạy lại các test cần thiết nếu môi trường cho phép.

Đối với lỗi Playwright WinError 5, kiểm tra nguyên nhân môi trường và khắc phục bằng phương pháp phù hợp, không vô hiệu hóa các biện pháp bảo mật hệ điều hành chỉ để test chạy.

Phân biệt kết quả lịch sử và kết quả của lần chạy hiện tại.

### 10.3. Ma trận truy vết yêu cầu

Xây dựng Requirements Traceability Matrix:

| Requirement ID | Business Rule | Use Case | Thành phần hiện thực | Test Case | Kết quả |
| -------------- | ------------- | -------- | -------------------- | --------- | ------- |

Kiểm tra các quy tắc BR01–BR19 và UC01–UC10 có bằng chứng kiểm chứng tương ứng.

### 10.4. Thiết kế thực nghiệm nghiên cứu

Trình bày:

- Câu hỏi nghiên cứu.
- Giả thuyết nếu đã được xác định.
- Dữ liệu và kịch bản.
- Seed.
- Mô hình đối chứng.
- Các cấu hình thực nghiệm.
- Giao thức chia tập.
- Tiêu chí lựa chọn mô hình.
- Tiêu chí đánh giá cảnh báo.
- Phương pháp thống kê và độ bất định.

Đối chiếu toàn bộ với các quyết định nghiên cứu đã khóa.

### 10.5. Kết quả thực nghiệm định lượng

Bắt buộc loại bỏ toàn bộ biểu thức template chưa được render, ví dụ các biểu thức thuộc dạng `n('rq1.s0.lr.wape20')`.

Tìm đúng nguồn số liệu và thay bằng giá trị thật.

Bổ sung bảng so sánh các mô hình thực sự đã được đánh giá.

Trình bày các chỉ số phù hợp với artifact hiện có:

- MAE.
- WAPE.
- Brier Score.
- ECE.
- Chi phí cảnh báo.
- Tỷ lệ cảnh báo sai.
- Tỷ lệ bỏ sót.
- Thời gian cảnh báo sớm.
- Độ phủ khoảng dự báo.
- Độ rộng khoảng dự báo.
- Khoảng tin cậy.
- Thời gian thực thi.

Không tự bổ sung giá trị nếu chỉ số chưa được đo.

Kiểm tra và phân tích các thực nghiệm E1–E7 thực sự tồn tại.

Không chỉ kể tên thực nghiệm mà phải giải thích mục tiêu, thiết kế, kết quả, ý nghĩa và giới hạn.

### 10.6. Biểu đồ kết quả

Tạo biểu đồ từ dữ liệu nguồn đã kiểm chứng, ưu tiên:

- So sánh sai số giữa các mô hình.
- Sai số theo mốc dự báo.
- Chi phí cảnh báo giữa các chính sách.
- Calibration Curve nếu có dữ liệu phù hợp.
- Độ phủ khoảng dự báo.
- Phân tích theo kịch bản.
- Phân tích độ nhạy.
- So sánh kết quả trên dữ liệu mô phỏng và Berka.

Mỗi biểu đồ phải có tên, đơn vị, chú giải, nguồn dữ liệu và đoạn phân tích tương ứng.

Không dùng biểu đồ trang trí hoặc biểu đồ không hỗ trợ câu hỏi nghiên cứu.

### 10.7. Phân tích lựa chọn mô hình

Giải thích tại sao LR được chọn làm mô hình active mặc dù RF hoặc XGBoost có thể tốt hơn ở một số kịch bản.

Phân tích dựa trên:

- Sai số dự báo.
- Chi phí cảnh báo.
- Độ ổn định.
- Độ phức tạp.
- Tiêu chí lựa chọn đã khóa.
- Khoảng tin cậy.
- Khả năng diễn giải.
- Các kết quả bất lợi và giới hạn.

Không tuyên bố LR luôn tốt nhất nếu dữ liệu không chứng minh điều đó.

### 10.8. Đánh giá dữ liệu Berka

Trình bày rõ nguồn dữ liệu, phương pháp xử lý, chia tập theo năm, tiêu chí đánh giá và kết quả thực tế.

Phân biệt:

- Dự báo trên dữ liệu mô phỏng.
- Kiểm tra ngoại suy trên dòng tiền ra của tài khoản ngân hàng Berka.
- Kiểm chứng trên chi tiêu hộ gia đình thực tế.

Không đánh đồng ba phạm vi trên.

Không tuyên bố đã kiểm chứng hiệu quả quản lý ngân sách hộ gia đình bằng dữ liệu Berka.

### 10.9. Đánh giá giá trị hệ thống thông tin

Không chỉ tập trung vào độ chính xác của mô hình.

Đánh giá hệ thống theo các khía cạnh:

- Khả năng đáp ứng yêu cầu nghiệp vụ.
- Chất lượng thông tin.
- Khả năng hỗ trợ ra quyết định.
- Khả năng kiểm soát ngân sách.
- Tính toàn vẹn dữ liệu.
- Khả năng truy vết.
- Khả năng vận hành.
- Khả năng bảo trì.
- Khả năng mở rộng và tích hợp.

Bổ sung bảng:

| Mục tiêu | Tiêu chí đánh giá | Minh chứng | Kết quả | Giới hạn |
| -------- | ----------------- | ---------- | ------- | -------- |

Phân biệt lợi ích đã được chứng minh và lợi ích kỳ vọng.

### 10.10. Thảo luận và giới hạn

Phân tích nguyên nhân của các kết quả thực nghiệm, những trường hợp hệ thống hoạt động tốt và những trường hợp còn hạn chế.

Phân loại giới hạn:

- Giới hạn dữ liệu.
- Giới hạn mô hình.
- Giới hạn phương pháp thực nghiệm.
- Giới hạn triển khai.
- Giới hạn đánh giá người dùng.
- Giới hạn khả năng khái quát.

Không lặp lại toàn bộ phần kết quả.

Không che giấu kết quả bất lợi.

## 11. Hoàn thiện phần Kết luận và hướng phát triển

Kết luận phải trả lời trực tiếp các mục tiêu đã đặt ra ở phần Mở đầu.

Trình bày rõ:

- Hệ thống đã xây dựng được gì.
- Các yêu cầu nghiệp vụ đã đáp ứng.
- Các kết quả nghiên cứu nổi bật.
- Đóng góp của hệ thống đối với bài toán hỗ trợ ra quyết định.
- Những nội dung chưa hoàn thành hoặc chưa được kiểm chứng.
- Các hướng phát triển tiếp theo.

Hướng phát triển phải có tính khả thi và được sắp xếp theo mức độ ưu tiên.

Không đưa các nội dung chưa hiện thực vào danh sách thành tựu đã đạt được.

## 12. Hoàn thiện tài liệu tham khảo

Rà soát toàn bộ tài liệu tham khảo hiện có.

Xác minh thông tin tác giả, năm, tên tài liệu, nhà xuất bản, DOI hoặc URL từ nguồn đáng tin cậy nếu có quyền truy cập.

Ưu tiên tài liệu về:

- Hệ thống thông tin quản lý.
- Decision Support Systems.
- Business Process Management.
- UML và BPMN.
- Phân tích và thiết kế hệ thống.
- Dự báo tài chính.
- Dự báo chuỗi thời gian.
- Machine Learning.
- Probability Calibration.
- Conformal Prediction.
- Phương pháp đánh giá mô hình.
- Nguồn dữ liệu Berka.
- Tài liệu chính thức của công nghệ sử dụng.

Chuẩn hóa theo kiểu trích dẫn mà giảng viên yêu cầu. Nếu không có yêu cầu cụ thể, sử dụng một chuẩn thống nhất, ưu tiên IEEE đối với báo cáo công nghệ thông tin.

Mỗi tài liệu tham khảo phải được trích dẫn tại vị trí phù hợp trong nội dung báo cáo.

Không bịa DOI, URL, số trang hoặc thông tin xuất bản.

Nếu không thể xác minh, ghi vào danh sách vấn đề cần xử lý; không tự đánh dấu verified: true.

Không đưa các cờ kỹ thuật như verified: false vào danh mục tài liệu tham khảo chính thức.

## 13. Yêu cầu về văn phong tiếng Việt

Viết toàn bộ báo cáo bằng tiếng Việt học thuật, tự nhiên, mạch lạc.

Tránh văn phong giống nhật ký phát triển phần mềm, hướng dẫn dành cho lập trình viên hoặc nội dung do công cụ tự động sinh.

Hạn chế:

- Lặp lại cùng một nhận định ở nhiều chương.
- Liệt kê đường dẫn tệp liên tục trong nội dung chính.
- Sử dụng quá nhiều thuật ngữ tiếng Anh không cần thiết.
- Viết các câu thiếu chủ ngữ hoặc thiếu kết nối.
- Những nhận định chung chung không có phân tích.
- Những đoạn chỉ liệt kê công nghệ mà không giải thích vai trò.
- Những cụm từ mang tính quảng cáo như tối ưu tuyệt đối, chính xác tuyệt đối hoặc bảo mật hoàn toàn.

Thống nhất thuật ngữ:

| Thuật ngữ tiếng Anh              | Cách sử dụng tiếng Việt       |
| -------------------------------- | ----------------------------- |
| Budget Period                    | Kỳ ngân sách                  |
| Budget Limit                     | Hạn mức ngân sách             |
| Transaction                      | Giao dịch                     |
| Forecast                         | Dự báo                        |
| Early Warning                    | Cảnh báo sớm                  |
| Decision                         | Quyết định                    |
| Reconciliation                   | Đối chiếu                     |
| Audit Trail                      | Lịch sử truy vết              |
| Feature                          | Đặc trưng                     |
| Data Leakage                     | Rò rỉ dữ liệu                 |
| Data Dictionary                  | Từ điển dữ liệu               |
| Confidence Interval              | Khoảng tin cậy                |
| Prediction Interval              | Khoảng dự báo                 |
| Stakeholder                      | Bên liên quan                 |
| Decision Support System          | Hệ thống hỗ trợ ra quyết định |
| Requirements Traceability Matrix | Ma trận truy vết yêu cầu      |

Khi thuật ngữ xuất hiện lần đầu, có thể ghi tiếng Việt kèm tiếng Anh hoặc chữ viết tắt trong ngoặc.

Phân biệt chính xác khoảng tin cậy và khoảng dự báo.

Giữ nguyên tên lớp, hàm, biến và định danh kỹ thuật khi cần đối chiếu với mã nguồn.

## 14. Yêu cầu về bảng biểu, sơ đồ và trình bày

- Tuân thủ định dạng trong mẫu của giảng viên.
- Thống nhất font chữ, kích thước chữ, khoảng cách dòng và heading.
- Hình ảnh có nền phù hợp để in.
- Sơ đồ có độ phân giải cao, ưu tiên định dạng vector nếu pipeline hỗ trợ.
- Không bị cắt nội dung, tràn lề hoặc chồng chữ.
- Caption phải nằm cùng trang với hình hoặc bảng tương ứng khi có thể.
- Tất cả bảng và hình được đánh số nhất quán.
- Tên bảng và hình phải phản ánh nội dung thực tế.
- Các bảng dài phải lặp lại hàng tiêu đề khi sang trang.
- Không ngắt các định danh kỹ thuật một cách khó đọc.
- Không để ký hiệu Markdown, thẻ HTML hoặc biểu thức template chưa xử lý.
- Không để lỗi Unicode.
- Không để trang trống không cần thiết.
- Mọi hình và bảng quan trọng đều phải được nhắc đến và phân tích trong nội dung.
- Mục lục, danh mục hình và danh mục bảng phải hoạt động đúng.
- Giữ báo cáo chính cô đọng; chuyển tài liệu kỹ thuật quá chi tiết sang phụ lục.

## 15. Tiêu chí đánh giá chất lượng mục tiêu

Sau khi sửa, hãy tự đánh giá theo thang điểm sau:

| Tiêu chí                                 | Điểm tối đa |
| ---------------------------------------- | ----------: |
| Bối cảnh, mục tiêu và giá trị đề tài     |        0,75 |
| Phân tích yêu cầu và quy trình nghiệp vụ |        1,50 |
| Mô hình hóa hệ thống                     |        1,50 |
| Kiến trúc và thiết kế cơ sở dữ liệu      |        1,25 |
| Thiết kế dự báo và hỗ trợ ra quyết định  |        1,25 |
| Hiện thực và minh chứng chức năng        |        1,00 |
| Kiểm thử và đánh giá hệ thống            |        1,00 |
| Thực nghiệm và phân tích khoa học        |        1,00 |
| Văn phong, bố cục và tài liệu tham khảo  |        0,75 |
| **Tổng cộng**                            |   **10,00** |

Đây là rubric mục tiêu nội bộ. Nếu repository có rubric chính thức của giảng viên thì phải ưu tiên rubric chính thức.

Không tự chấm 10/10 khi vẫn còn lỗi, thiếu minh chứng hoặc các yêu cầu chưa được đáp ứng.

## 16. Quy trình thực hiện

### Giai đoạn 1 – Audit

- Kiểm tra repository và báo cáo hiện tại.
- Xác định các nguồn dữ liệu chuẩn.
- Đối chiếu với mẫu giảng viên.
- Phát hiện thiếu sót, mâu thuẫn và nội dung lặp.
- Lập danh sách các thay đổi.

### Giai đoạn 2 – Hoàn thiện nội dung nghiệp vụ

- Viết lại Mở đầu.
- Hoàn thiện Chương 1.
- Chuẩn hóa yêu cầu chức năng, phi chức năng và quy tắc nghiệp vụ.
- Hoàn thiện AS-IS và TO-BE.

### Giai đoạn 3 – Hoàn thiện thiết kế

- Sửa và bổ sung sơ đồ UML.
- Hoàn thiện DFD, BPMN và ERD.
- Bổ sung kiến trúc, cơ sở dữ liệu và thiết kế hỗ trợ ra quyết định.
- Kiểm tra tính nhất quán giữa sơ đồ và mã nguồn.

### Giai đoạn 4 – Hoàn thiện hiện thực và đánh giá

- Bổ sung minh chứng giao diện.
- Kiểm tra kết quả kiểm thử.
- Trích xuất kết quả thực nghiệm thật.
- Tạo bảng và biểu đồ.
- Hoàn thiện phân tích, thảo luận và kết luận.

### Giai đoạn 5 – Tái tạo và kiểm tra báo cáo

- Sửa pipeline sinh báo cáo tại nguồn.
- Tạo lại báo cáo DOCX.
- Kiểm tra lỗi template.
- Kiểm tra encoding.
- Kiểm tra bảng biểu và sơ đồ.
- Kiểm tra số trang nội dung chính.
- Đối chiếu số liệu với artifact.
- Kiểm tra trích dẫn.
- Render và rà soát trực quan từng trang nếu công cụ hỗ trợ.
- Chạy lại các kiểm tra phù hợp để bảo đảm không làm hỏng dự án.

## 17. Sản phẩm bàn giao

Tạo các sản phẩm sau hoặc sử dụng đường dẫn tương đương phù hợp với cấu trúc repository:

### Sản phẩm 1: Báo cáo hoàn chỉnh

`Bao_cao_tieu_luan_Final.docx`

Nếu công cụ hỗ trợ, xuất thêm:

`Bao_cao_tieu_luan_Final.pdf`

### Sản phẩm 2: Báo cáo kiểm tra chất lượng

`docs/report/FINAL_REPORT_AUDIT.md`

Bao gồm:

- Điểm đánh giá trước khi chỉnh sửa.
- Các vấn đề đã phát hiện.
- Nội dung đã chỉnh sửa.
- Minh chứng tương ứng.
- Điểm đánh giá sau khi chỉnh sửa.
- Các vấn đề chưa thể xử lý.
- Lý do và hướng xử lý tiếp theo.

### Sản phẩm 3: Nhật ký thay đổi

`docs/report/REPORT_CHANGELOG.md`

Ghi rõ:

| ID  | Chương/mục | Vấn đề cũ | Nội dung đã sửa | Nguồn kiểm chứng | Trạng thái |
| --- | ---------- | --------- | --------------- | ---------------- | ---------- |

### Sản phẩm 4: Checklist trước khi nộp

`docs/report/FINAL_SUBMISSION_CHECKLIST.md`

Checklist phải phân biệt:

- Hoàn thành và đã kiểm chứng.
- Hoàn thành nhưng chưa kiểm chứng.
- Chưa hoàn thành.
- Cần thành viên nhóm cung cấp thông tin.

## 18. Điều kiện nghiệm thu cuối cùng

Báo cáo chỉ được xem là đạt yêu cầu khi:

- Không còn biểu thức template chưa render trong nội dung chính.
- Không còn lỗi encoding tiếng Việt.
- Không còn ký hiệu Markdown hoặc HTML bị render sai.
- Không còn sơ đồ bị cắt hoặc không đọc được.
- Không còn lỗi đánh số chương, mục, hình và bảng.
- Không còn nội dung lặp lại không cần thiết.
- Không còn kết quả thực nghiệm không có nguồn kiểm chứng.
- Không còn tuyên bố chức năng đã hoàn thành khi chưa được hiện thực.
- Không còn nhầm lẫn giữa kết quả mô phỏng và hiệu quả thực tế.
- Các quy tắc nghiệp vụ, Use Case, sơ đồ, mã nguồn và test nhất quán.
- Kết quả nghiên cứu được trình bày đầy đủ bằng số liệu và phân tích.
- Giá trị của đề tài dưới góc độ Hệ thống thông tin được thể hiện rõ.
- Nội dung chính tuân thủ giới hạn trang của giảng viên.
- Các giới hạn chưa khắc phục được liệt kê minh bạch.
- Các tệp nguồn sinh báo cáo đã được cập nhật đồng bộ.
- Không làm hỏng những chức năng đang hoạt động của dự án.

Hãy thực hiện toàn bộ nhiệm vụ theo từng giai đoạn, chủ động kiểm chứng và sửa lỗi.

Không chỉ đưa ra nhận xét hoặc hướng dẫn chung chung. Hãy trực tiếp chỉnh sửa các tệp cần thiết trong repository, tái tạo báo cáo và kiểm tra chất lượng đầu ra.

Mục tiêu cuối cùng là một báo cáo đồ án Hệ thống thông tin có nội dung chặt chẽ, chuyên nghiệp, có chiều sâu nghiệp vụ, có bằng chứng kỹ thuật và nghiên cứu khoa học, đủ khả năng bảo vệ trước những câu hỏi phản biện khó của giảng viên.
