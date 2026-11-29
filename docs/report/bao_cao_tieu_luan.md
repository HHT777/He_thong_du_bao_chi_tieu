<!-- Generated from maintained sections and result artifacts; do not edit this export. -->
# Báo cáo tiểu luận

> Bản dựng nháp; thông tin hành chính còn TODO và cần nhóm rà soát trước khi nộp.

# Mở đầu

## Bối cảnh và lý do chọn đề tài

Theo dõi ngân sách cần liên kết hạn mức, giao dịch, thời điểm ghi nhận và quyết định xử lý khi chi tiêu có nguy cơ vượt mức. Nếu tổng hợp chỉ thực hiện ở cuối kỳ, người dùng có thể thiếu thông tin để xem xét sớm. Đây là động cơ thiết kế của đề tài, không phải kết luận từ khảo sát người dùng: quy trình AS-IS trong tài liệu hiện có vẫn là giả định chưa được xác nhận bằng phỏng vấn hay dữ liệu thực địa.

Đồ án xây dựng nguyên mẫu quản lý ngân sách có dự báo và cảnh báo sớm, đồng thời đánh giá phương pháp dự báo theo giao thức có seed và cấu hình tường minh. Kết quả mô phỏng **chỉ áp dụng cho các kịch bản đã tạo**. Phần Berka là dòng tiền ra tài khoản ngân hàng, không phải dữ liệu chi tiêu hộ gia đình có phân loại.

## Mục tiêu và liên hệ chuẩn đầu ra

| Mục tiêu | Kết quả hướng tới | Chuẩn đầu ra | Minh chứng |
|---|---|---|---|
| Mô hình hóa quy trình và yêu cầu | Truy vết từ BR/UC tới sơ đồ, hiện thực và kiểm thử. | LO1 | Ma trận truy vết, đặc tả UC và test. |
| Xây dựng nguyên mẫu hỗ trợ quyết định | Hiển thị chi lũy kế, dự báo, giải thích cảnh báo, quyết định và đối chiếu. | LO2 | Mã ứng dụng, ảnh giao diện, API và test. |
| Đánh giá khả năng dự báo/cảnh báo | So sánh theo giao thức đã khóa và báo cả kết quả bất lợi. | LO2 | JSON trong artifacts/results và báo cáo kết quả. |
| Đề xuất vận hành/chuyển giao | Nêu trách nhiệm, rủi ro và KPI cần đo trước triển khai. | LO3 | Chương thiết kế và phần giới hạn. |

LO3 được thể hiện ở phần đề xuất; lợi ích chuyển đổi số, thay đổi hành vi và hiệu quả kinh tế chưa được đo.

## Đối tượng, phạm vi và sản phẩm

Đối tượng phần mềm là quy trình quản lý kỳ ngân sách, hạn mức có phiên bản, giao dịch, dự báo theo mốc, cảnh báo, quyết định, đóng kỳ, đối chiếu và truy vết. Nghiên cứu gồm dữ liệu mô phỏng cùng phép kiểm tra ngoại suy trên Berka. Nhập CSV, kết nối trực tiếp ngân hàng/ví, thông báo ngoài ứng dụng và đánh giá người dùng chưa nằm trong năng lực đã xác nhận.

Sản phẩm gồm mã ứng dụng, migration, kiểm thử, artifact JSON, sơ đồ có truy vết, tài liệu và bản báo cáo Word/Markdown. Thông tin hành chính còn TODO cho tới khi nhóm cung cấp dữ liệu đã xác nhận. Phụ lục không tính vào giới hạn 15–25 trang nội dung chính theo xác nhận của giảng viên.

## Phương pháp và bố cục

Nghiệp vụ được phân tích từ tài liệu và bộ quy tắc, mô hình bằng use case/luồng, sau đó truy vết tới hiện thực và kiểm thử. Nghiên cứu dùng bộ sinh có seed; dữ liệu được chia theo thời gian; validation dùng cho hiệu chuẩn/chọn ngưỡng và test chỉ chấm phương án đã khóa. So sánh cặp dùng cùng đơn vị, mốc và tập kiểm tra; khoảng tin cậy bootstrap và phân tích theo seed được báo riêng khi có.

Berka được xem là kiểm tra ngoại suy có giới hạn, chia theo năm lịch với sàn chi được xác định từ giai đoạn huấn luyện. Không dùng kết quả này để kết luận về hộ gia đình hoặc tự thay đổi quyết định mô hình đã khóa. Chương 1 phân tích bài toán/yêu cầu; Chương 2 mô hình hóa; Chương 3 trình bày thiết kế; Chương 4 mô tả hiện thực; Chương 5 đánh giá và giới hạn; cuối báo cáo tổng kết đóng góp và việc cần xác minh.
# Chương 1. Phân tích yêu cầu hệ thống

## 1.1 Bài toán và phạm vi nghiệp vụ

Đề tài xem xét việc theo dõi ngân sách theo kỳ tháng: người dùng thiết lập hạn mức, ghi nhận giao dịch, quan sát chi lũy kế và nhận thông tin về nguy cơ vượt trước khi kỳ kết thúc. Hệ thống hỗ trợ người dùng xem xét và ra quyết định; không tự kiểm soát hoặc cắt khoản chi. Phần mềm cũng không đo tác động của việc sử dụng hệ thống lên hành vi hay kết quả tài chính.

## 1.2 Cơ sở khái niệm và phương pháp phân tích

Phân tích yêu cầu kết hợp mô tả quy trình, use case, quy tắc nghiệp vụ và truy vết tới thành phần hiện thực cùng kiểm thử. UML biểu diễn mục tiêu, luồng, trạng thái và cấu trúc [1]; BPMN cung cấp ký hiệu mô hình hóa quy trình [2]. Các sơ đồ của đồ án là mô hình mô tả, không phải bằng chứng rằng quy trình được thực thi bởi bộ máy BPMN.

Trong phần nghiên cứu, WAPE mô tả sai số tuyệt đối tổng hợp theo tổng giá trị thực [3]; Brier score đo sai số của dự báo xác suất nhị phân [4]; ECE tóm tắt hiệu chuẩn theo các nhóm xác suất và phụ thuộc cách chia nhóm [7]. Khoảng dự báo conformal được hiệu chuẩn từ phần dư validation [8]. Các chỉ số này mô tả tập dữ liệu đã đánh giá, không bảo đảm hiệu quả ở nhóm hoặc môi trường khác.

## 1.3 Hiện trạng và quy trình đề xuất

| Khía cạnh | Hiện trạng (AS-IS, giả định từ tài liệu) | Quy trình đề xuất (TO-BE) |
|---|---|---|
| Ghi nhận | Người dùng tự ghi khoản chi; thời điểm cập nhật có thể không đều. Chưa khảo sát để xác nhận giả định này. | Ghi giao dịch cùng ngày phát sinh và thời điểm nhập riêng. |
| Theo dõi | Cộng tổng và so hạn mức khi người dùng tự kiểm tra. | Hiển thị chi lũy kế, hạn mức có hiệu lực và dự báo tại các mốc. |
| Xử lý nguy cơ | Có thể chỉ nhận ra vượt sau khi kỳ kết thúc. | Cảnh báo có giải thích; chủ ngân sách chọn xác nhận, bác bỏ có lý do hoặc hoãn. |
| Kết thúc kỳ | Đối chiếu thủ công, khó nối lại dự báo và hành động trước đó. | Đóng kỳ, so kết quả thực tế với dự báo/cảnh báo đã lưu và truy vết lịch sử. |

Luồng TO-BE là mở kỳ → đặt hạn mức → nhập và rà soát giao dịch → xem dự báo/cảnh báo → ghi quyết định → đóng kỳ → đối chiếu và truy vết. Giao dịch nhập muộn không được đưa ngược vào dự báo tại mốc cũ. Mô tả AS-IS vẫn là giả định chưa được khảo sát thực địa.

## 1.4 Bên liên quan và yêu cầu chức năng

| Bên liên quan | Mối quan tâm | Vai trò trong phạm vi đồ án |
|---|---|---|
| Chủ ngân sách | Theo dõi khoản chi, xem căn cứ cảnh báo, quyết định xử lý. | Tác nhân nghiệp vụ chính và người chịu trách nhiệm dữ liệu nhập. |
| Hệ thống | Kiểm tra dữ liệu, tính dự báo, phát cảnh báo, bảo toàn lịch sử. | Tự động hóa các bước theo quy tắc; không thay quyết định người dùng. |
| Người vận hành kỹ thuật | Migration, cấu hình, sao lưu và chẩn đoán. | Vai trò bàn giao đề xuất; chưa được đánh giá trong tổ chức thật. |

Các yêu cầu chức năng được tổ chức theo vòng đời: quản lý kỳ và hạn mức; ghi, sửa và rà soát giao dịch; quản lý nhóm chi; xem tổng quan và dự báo; xử lý cảnh báo; đóng kỳ, đối chiếu và xem lịch sử. Đặc tả luồng chính, thay thế và ngoại lệ của UC01–UC10 nằm ở phụ lục; các mã nghiệp vụ được ánh xạ tới hiện thực và kiểm thử trong ma trận truy vết.

## 1.5 Yêu cầu phi chức năng và tiêu chí chất lượng

| Mã | Yêu cầu | Cách kiểm chứng trong phạm vi hiện có |
|---|---|---|
| NFR-01 | Chỉ chủ sở hữu được truy cập dữ liệu; truy cập chéo không tiết lộ tài nguyên. | Kiểm thử quyền sở hữu ở domain/API. |
| NFR-02 | Tiền lưu trong DB/API bằng số nguyên đồng; lịch sử hạn mức, revision và quyết định không bị ghi đè. | Ràng buộc, migration và trigger SQLite. |
| NFR-03 | Dự báo tại mốc chỉ dùng giao dịch có ngày giao dịch và ngày nhập không sau mốc. | Kiểm thử BR06 ở domain, API và fixture. |
| NFR-04 | Kết quả nghiên cứu có cấu hình, seed, phiên bản thư viện và nguồn JSON. | Đối chiếu artifact và công cụ sinh số liệu. |
| NFR-05 | Lỗi API không lộ chi tiết nội bộ; hướng dẫn chạy được trên Windows. | Kiểm thử API và lệnh dự án; không thay thế đánh giá production. |

Các kiểm thử tự động chứng minh hành vi trong điều kiện chạy được, nhưng chưa tương đương kiểm thử tải qua mạng, đánh giá khả năng tiếp cận có người dùng hay vận hành nhiều instance.

## 1.6 Quy tắc nghiệp vụ và điểm cần kiểm soát

Bộ BR01–BR19 quy định phạm vi kỳ và chủ sở hữu, hạn mức có phiên bản, dữ liệu as-of, cảnh báo, quyết định, rà soát và đối chiếu. Các điểm rủi ro cao gồm BR06 loại giao dịch nhập sau mốc; BR07 giữ revision và không viết lại cảnh báo; BR11–BR15 điều khiển điều kiện và vòng đời cảnh báo; BR17 yêu cầu lý do khi sửa sau đóng kỳ; BR18 giữ riêng hai định nghĩa vượt; BR19 cô lập theo người dùng.

BR08, BR09, BR11, BR13, BR16 và BR18 mang trạng thái đề xuất/cần chốt trong tài liệu quy tắc; ứng dụng sử dụng cấu hình đã khóa cho phạm vi đồ án. Danh sách điều kiện và kiểm thử tương ứng tiếp tục được quản lý ở nguồn quy tắc và ma trận truy vết để tránh tạo bản sao dễ sai khác.
# Chương 2. Mô hình hóa chức năng và cấu trúc

Use case diagram và các sơ đồ hoạt động/tuần tự biểu diễn UC01–UC10 cùng các luồng nhập giao dịch, dự báo–cảnh báo–quyết định, và đóng kỳ. Domain model trình bày khái niệm nghiệp vụ; class diagram lấy lớp thật từ ORM, domain, schema và gói service/router. Services/routers là module có hàm, không được mô hình hóa thành lớp nghiệp vụ giả.

Nguồn `.puml`, ảnh kết xuất và truy vết từng phần tử lần lượt ở `docs/report/diagrams/`, `docs/report/figures/` và `docs/report/diagram_trace.md`. Đặc tả UC theo bảng mẫu nằm ở `sections/uc_specs.md`; UC không có đặc tả gốc được đánh dấu suy ra từ hiện thực.

## 2.1 Phạm vi tác nhân và use case

Tác nhân nghiệp vụ chính là chủ ngân sách đã đăng nhập. Use case tổ chức theo vòng đời kỳ: chuẩn bị hạn mức, ghi nhận khoản chi, theo dõi và dự báo, xử lý cảnh báo, đóng kỳ rồi tra cứu. Quan hệ include/extend chỉ giữ khi nguồn UC hoặc mã xác nhận; không thêm tác nhân độc lập để minh họa chức năng demo. Điều khiển demo được ghi chú là chỉ có khi cấu hình demo bật.

Sơ đồ use case phân biệt mục tiêu người dùng với bước nội bộ. Người dùng yêu cầu xem dự báo; hệ thống lấy giao dịch đủ điều kiện và phiên bản hạn mức rồi mới tính kết quả. Người dùng không gọi trực tiếp thành phần mô hình. Thao tác quyết định cảnh báo là mục tiêu riêng vì nó ghi trạng thái và có thể cần lý do, còn việc tạo forecast là một phần xử lý của hệ thống.

Đặc tả đầy đủ dùng cùng khung: mã/tên, mục đích, mô tả, tác nhân, tiền điều kiện, hậu điều kiện, luồng chính, luồng phụ và ngoại lệ. UC có tài liệu gốc được giữ theo nguồn; mục suy ra từ hiện thực chỉ nói điều mã và test hỗ trợ. Điều kiện trước/sau làm rõ trạng thái cần bảo toàn, chẳng hạn hạn mức mới không ghi đè bản cũ. Bảng đầy đủ ở phụ lục giúp phần thân dễ đọc mà vẫn giữ khả năng kiểm tra.

## 2.2 Luồng hoạt động nhập giao dịch

Luồng nhập bắt đầu từ dữ liệu người dùng và đi qua kiểm tra định dạng, quyền sở hữu, ngày giao dịch, thời điểm nhập và nghi trùng. Phát hiện nghi trùng là bước xác nhận chứ không phải từ chối mặc định: chủ ngân sách xem thông tin để quyết định có ghi tiếp hay không. Khi ghi, hệ thống tạo giao dịch có dấu thời gian nhập; chỉnh sửa sau đó tạo revision thay vì xóa dấu vết ban đầu.

Thời điểm nhập là yếu tố nghiệp vụ. Giao dịch có ngày giao dịch không sau mốc nhưng được nhập sau mốc không được làm thay đổi dự báo đã lập tại mốc đó. Sơ đồ biểu diễn `entered_at` song song với ngày nghiệp vụ, và test BR06 so sánh dự báo trước/sau khi thêm dữ liệu đến muộn. Rà soát khoản lớn theo BR16 là nhánh cần người dùng chú ý, không phải bằng chứng khoản đó sai.

## 2.3 Luồng dự báo, cảnh báo và quyết định

Khi đến một mốc, hệ thống lấy dữ liệu as-of, tổng hợp chi đã biết, lấy phiên bản hạn mức có hiệu lực và gọi pipeline dự báo. Dự báo gắn với kỳ, mốc và thời điểm tính để truy vết. Sau đó điều kiện ngưỡng theo cấu hình được áp dụng. Nếu chưa thỏa thì không tạo cảnh báo; nếu thỏa thì cảnh báo lưu giải thích để người dùng xem lại.

Trạng thái cảnh báo tách khỏi trạng thái quyết định. Người dùng có thể xác nhận, bác bỏ hoặc hoãn theo điều kiện đã định. Bác bỏ cần lý do; khi sửa dữ liệu hoặc hạn mức, hệ thống không sửa ngược cảnh báo đã phát sinh mà tạo lịch sử liên quan. Điều kiện phát lại được xử lý theo cấu hình, nhờ vậy lần chạy lại không tạo cảnh báo trùng nhưng thay đổi đủ điều kiện vẫn có thể được xét theo quy tắc.

## 2.4 Domain model và cấu trúc lớp

Domain model mô tả khái niệm như kỳ, giao dịch, hạn mức, dự báo, cảnh báo, quyết định và đối chiếu mà không gắn chúng với bảng SQL. Class diagram ở mức mã chỉ dùng lớp ORM, domain và schema thực có trong kiểm kê. Domain tập trung quy tắc thuần để kiểm tra độc lập; service điều phối truy vấn và giao dịch; router ánh xạ HTTP; schema kiểm tra dữ liệu vào/ra. Không tạo class giả cho module chỉ chứa hàm.

Các lớp domain có vai trò khác nhau: mô hình hóa số tiền và khoảng ngày, quy tắc ngưỡng, trạng thái cảnh báo, kết quả dự báo và đối chiếu. Bảng ORM giữ khóa, quan hệ, mặc định và ràng buộc SQLite. Schema API là hợp đồng qua biên ứng dụng, không phải bản sao domain. Danh sách thành phần và mô tả đúng theo docstring được sinh tại `docs/report/code_inventory.md`; lớp không có mô tả không được tự suy diễn.

## 2.5 Tương tác giữa giao diện và backend

Sequence diagram lần theo một yêu cầu qua giao diện JavaScript, router, service, domain và kho dữ liệu. Tên thông điệp phải ứng với hàm thật; phần chưa hiện thực được đánh dấu đề xuất. Mục đích là làm rõ nơi đặt quyết định nghiệp vụ và nơi lưu bằng chứng. Giao diện gửi dữ liệu và hiển thị; router xác thực hợp đồng; service xác định chủ sở hữu và điều phối; domain tính theo quy tắc; lớp dữ liệu thực thi truy vấn và ràng buộc.

Các luồng được mô hình hóa gồm tạo giao dịch, chạy dự báo, ra quyết định và đóng kỳ. Khi lỗi xảy ra, API trả mã và thông báo chung; log máy chủ giữ chi tiết kỹ thuật cần chẩn đoán. Giao diện xử lý lỗi bằng thông báo đọc được thay vì hiển thị stack trace. Sequence không thể hiện các tác vụ chưa có như nhập CSV hay tích hợp ngân hàng, trừ khi ghi nhãn đề xuất.

## 2.6 Cách đọc bộ sơ đồ

Sơ đồ hoạt động giải thích điều kiện và nhánh nghiệp vụ; sequence làm rõ thứ tự lời gọi; state diagram tập trung vòng đời; DFD phân biệt tiến trình, kho và luồng dữ liệu; class diagram gắn cấu trúc thực. ERD và data dictionary lấy từ metadata rồi đối chiếu migration. PlantUML nguồn được giữ cùng ảnh PNG để sửa được; `diagram_trace.md` là chỉ mục truy ngược từng phần tử về mã hoặc BR/UC.

Sơ đồ BPMN-style TO-BE thể hiện bàn giao giữa chủ ngân sách, giao diện và hệ thống. BPMN AS-IS lấy từ tài liệu cũ hoặc gắn rõ giả định ở phần không có chứng cứ. Gantt tách commit đã xảy ra khỏi roadmap đề xuất. Các quy ước này tránh biến hình minh họa thành bằng chứng cho quy trình hay tính năng chưa được xác nhận.

![Use case UC01–UC10](docs/report/figures/01_usecase.png)


![Hoạt động nhập giao dịch](docs/report/figures/02_activity_nhap_giao_dich.png)

# Chương 3. Thiết kế và giải pháp

## 3.1 Kiến trúc tổng thể và mô hình quyết định

Trình duyệt gọi FastAPI router; router xác thực hợp đồng HTTP và chuyển yêu cầu cho service; quy tắc thuần đặt trong domain; SQLAlchemy lưu dữ liệu vào SQLite. Lõi nghiên cứu cung cấp pipeline dự báo được service gọi. Sản phẩm dùng LR cùng chính sách cảnh báo theta theo quyết định đã khóa; xác suất vượt là thông tin bổ sung, không thay thế chính sách cảnh báo.

## 3.2 Lựa chọn công nghệ

| Công nghệ | Vai trò | Lý do phù hợp | Giới hạn được ghi nhận |
|---|---|---|---|
| FastAPI | API HTTP và tài liệu hợp đồng. | Tách router khỏi điều phối nghiệp vụ; hỗ trợ kiểm tra request/response. | Chưa đo tải production. |
| SQLite và SQLAlchemy | Lưu trữ, ràng buộc và truy vấn. | Dễ chạy cục bộ; migration đối chiếu được từ DB trống. | Chưa xác nhận nhiều tiến trình ghi đồng thời. |
| Alembic | Quản lý tiến hóa schema. | Có thể nâng cấp và kiểm tra revision từ DB mới. | Quản trị migration vẫn cần quy trình bàn giao. |
| HTML/JavaScript ES modules | Giao diện không có bước build. | Chạy trực tiếp cùng ứng dụng và có thể kiểm thử trình duyệt. | Chưa có đánh giá người dùng/ma trận thiết bị. |
| scikit-learn và XGBoost | Mô hình nghiên cứu và pipeline dự báo. | So sánh LR, RF, XGB trong giao thức đã khóa. | Kết quả phụ thuộc dữ liệu và phiên bản thư viện. |

Lựa chọn này phục vụ nguyên mẫu và tái lập trong phạm vi đồ án; không phải kết luận tối ưu cho triển khai nhiều người dùng.

## 3.3 Giao diện và chất lượng thông tin

Dashboard trình bày chi lũy kế, tỷ lệ dùng hạn mức, dự báo cuối kỳ và xác suất vượt nếu có; biểu đồ có bảng dữ liệu đi kèm. Thẻ cảnh báo nêu dự báo, hạn mức tại thời điểm phát, chênh lệch và thông tin giải thích. Các màn giao dịch, hạn mức, cảnh báo, đóng kỳ, truy vết và Lab nối các bước nghiệp vụ. Dữ liệu demo được gắn nhãn mô phỏng; số liệu nghiên cứu được lấy từ artifact, không tính lại trong trình duyệt.

## 3.4 Quy trình vận hành và trách nhiệm

Vòng đời vận hành gồm mở kỳ, đặt hạn mức, nhập và rà soát giao dịch, chạy dự báo ở mốc cấu hình, xem cảnh báo và quyết định, đóng kỳ rồi đối chiếu/truy vết. Chủ ngân sách nhập và rà soát dữ liệu, sau đó tự quyết định cách xử lý cảnh báo; hệ thống kiểm tra, tính toán và lưu dấu vết. Vai trò vận hành kỹ thuật cần được nhóm phân công khi bàn giao.

Các chỉ số có thể theo dõi gồm mức đầy đủ dữ liệu, dự báo được tạo đúng mốc, phản hồi cảnh báo và lỗi sinh dự báo. Chưa có số đo vận hành dài hạn; số liệu demo không được diễn giải như KPI của người dùng thật.

## 3.5 Luồng dữ liệu và thành phần dự báo

Yêu cầu dự báo xác định người dùng và kỳ; truy vấn giao dịch thỏa cả ngày giao dịch lẫn thời điểm nhập; tổng hợp chi đã biết; chọn phiên bản hạn mức; dựng đặc trưng; gọi mô hình active; tính khoảng dự báo và điều kiện cảnh báo; cuối cùng lưu kết quả để tra cứu. Khóa kỳ, mốc và dữ liệu as-of giúp truy ngược đầu vào. Giao dịch nhập sau mốc không được đưa vào dự báo quá khứ.

Mô hình được đánh giá trong kho mã không đồng nghĩa sản phẩm tự huấn luyện lại khi chạy. Artifact active mô tả mô hình, chính sách và giới hạn; thay đổi mô hình cần quyết định có phiên bản và thực nghiệm mới. Khoảng dự báo phản ánh bất định của tổng chi; cảnh báo là hành động dựa trên ngưỡng cấu hình. Hai khái niệm liên quan nhưng không thay thế nhau.

## 3.6 Thiết kế cơ sở dữ liệu và toàn vẹn

Lược đồ gồm 10 bảng nghiệp vụ, được sinh từ metadata ORM và đối chiếu với SQLite sau migration. Quan hệ người sở hữu giúp truy vấn ràng buộc theo user_id. Từ điển dữ liệu nêu kiểu, ràng buộc, mặc định, NULL và diễn giải dựa trên mã. Các bảng hạn mức, revision giao dịch và quyết định chỉ-thêm-dòng; service từ chối thao tác vi phạm và trigger SQLite chặn UPDATE/DELETE cả khi ghi trực tiếp.

Migration là nguồn triển khai schema; metadata ORM là nguồn tài liệu. Kiểm thử tạo DB rỗng, chạy upgrade, xác nhận bảng/cột/trigger rồi downgrade và upgrade lại. Ứng dụng kiểm tra revision trước phục vụ yêu cầu và không tự tạo bảng bằng create_all.

## 3.7 Chuyển giao, tích hợp và bảo mật

Đường chạy phát triển tạo môi trường ảo, cài phụ thuộc và gọi tác vụ qua scripts/tasks.py. Lệnh run nâng cấp DB trước khi khởi động; nếu khởi động trực tiếp với DB chưa ở head, ứng dụng dừng và chỉ hướng dẫn migration. Chức năng demo bật riêng bằng cấu hình, mang nhãn dữ liệu mô phỏng và không đại diện cho kết quả nghiên cứu.

REST API và pipeline dự báo là tích hợp hiện thực. Nhập CSV, kết nối ngân hàng/ví và thông báo ngoài ứng dụng chưa hiện thực. Kiểm soát hiện có gồm xác thực, truy vấn theo chủ sở hữu, không lưu bí mật trong kho mã, giảm dữ liệu nhạy cảm trong log và giới hạn route demo theo cấu hình. Bộ đếm đăng nhập còn theo tiến trình nên chưa chứng minh giới hạn nhất quán khi chạy nhiều instance; Docker daemon và triển khai production cũng chưa được xác nhận.

Chưa có đánh giá pháp lý hay đánh giá tác động dữ liệu cá nhân. Trước triển khai thực tế cần xác định mục đích, thời hạn lưu, quyền truy cập nội bộ, sao lưu và quy trình ứng phó sự cố. Các nội dung này là yêu cầu bàn giao/đề xuất, không phải năng lực đã đo.

![Quy trình TO-BE (BPMN-style)](docs/report/figures/16_bpmn_to_be.png)


![Quan hệ dữ liệu nghiệp vụ](docs/report/figures/erd.png)

# Chương 4. Hiện thực

Ứng dụng sử dụng Python/FastAPI, SQLAlchemy, Alembic, SQLite và frontend HTML/JavaScript ES modules không có bước build. Các phiên bản lấy từ `pyproject.toml`. API xác thực người dùng, lọc dữ liệu theo chủ sở hữu; logic quy tắc thuần đặt trong `app/domain/`. Migration tạo schema và trigger chỉ-thêm-dòng. Mô hình active được nạp từ artifact đã chọn; dự báo lưu snapshot để cảnh báo và đối chiếu không viết lại kết quả lịch sử.

Lệnh thống nhất nằm trong `scripts/tasks.py`; CI định nghĩa kiểm tra tự động. Cách chạy, biến môi trường và giới hạn môi trường được mô tả trong README và `docs/security.md`. Việc Docker chưa chạy thành công phải được giữ đúng trạng thái, không suy ra từ việc file cấu hình tồn tại.

## 4.1 Công nghệ và tổ chức mã

Backend dùng Python, FastAPI, SQLAlchemy và SQLite; migration được điều khiển qua Alembic. Frontend là HTML và JavaScript ES modules thuần, không cần bước build. Phần mô hình dùng thư viện khoa học được khai báo ở `pyproject.toml`; môi trường phải theo cấu hình dự án để so sánh thực nghiệm có thể tái lập. Phiên bản thực tế được xác nhận từ venv, không lấy từ trí nhớ hoặc tài liệu thứ cấp.

Mã chia theo trách nhiệm. `app/routers/` khai báo HTTP và xác thực; `app/services/` điều phối nghiệp vụ và truy vấn; `app/domain/` giữ tính toán và quy tắc thuần; `app/schemas/` định nghĩa hợp đồng request/response; `app/db/` giữ model và session. `src/ngansach/` là lõi nghiên cứu dùng lại đặc trưng, mô hình và chấm điểm. Kiểm kê AST ở `docs/report/code_inventory.md` là chỉ mục tên thật; thành phần không có docstring được đánh dấu rõ.

## 4.2 Cài đặt và khởi động

Trong PowerShell, người dùng tạo môi trường ảo, kích hoạt rồi gọi setup. Lệnh run qua `tasks.py` migrate DB cấu hình trước khi chạy Uvicorn. Khi DB chưa ở revision head nếu bỏ qua đường run, ứng dụng từ chối phục vụ và hướng dẫn nâng cấp schema. Cách này làm rõ trách nhiệm schema và tránh lỗi thiếu bảng xuất hiện muộn ở lần đăng ký đầu tiên.

Đối với demo, đặt `DEMO_MODE=true` trong phiên PowerShell, sau đó chạy `scripts/tasks.py demo` và dùng nút đăng nhập demo trên trang. Không dùng tài khoản hay dữ liệu thô cá nhân cho màn trình bày. Test trình duyệt cần Chromium Playwright sẵn; build báo cáo ghi trạng thái thăm dò trình duyệt thay vì tính test chưa chạy thành Pass.

## 4.3 Tự động hóa chất lượng và cấu hình

`scripts/tasks.py` là điểm vào cho lint, test nhanh, check, run, thực nghiệm, e2e và tạo báo cáo. `check` kết hợp Ruff, pytest nhanh, truy vết BR/UC và checksum legacy. `report` tái tạo bảng số, sơ đồ nếu công cụ sẵn, báo cáo test, Word nháp, slide và kiểm tra số trôi. Các lệnh độc lập vẫn gọi được để chẩn đoán từng bước.

Thông tin bí mật lấy từ môi trường; `.env` là tệp cục bộ và bị loại khỏi kiểm soát phiên bản. DEMO_MODE là cờ cho route và điều khiển demo. Cấu hình mốc, θ, chính sách và giới hạn huấn luyện có tên thay vì rải số trong mã. Thay đổi giá trị đã khóa cần quyết định mới và thực nghiệm mới, không chỉnh theo đầu ra thuận tiện.

## 4.4 Giới hạn hiện thực

Ứng dụng dùng SQLite và bộ đếm đăng nhập trong bộ nhớ tiến trình. Vì vậy chưa thể suy ra khả năng hoạt động nhiều instance, đồng bộ bộ đếm hay chịu lỗi cao. Dockerfile/Compose có cấu hình nhưng build và healthcheck chỉ được xác nhận khi thực sự chạy được daemon. Hướng dẫn giữ trạng thái chưa xác nhận này thay vì mô tả như kiểm thử thành công.

![Giao diện tổng quan — dữ liệu demo](docs/screenshots/stage_c_dashboard_1280.png)


![Giao diện cảnh báo — dữ liệu demo](docs/screenshots/stage_c_alerts_1280.png)


![Giao diện đóng kỳ và đối chiếu — dữ liệu demo](docs/screenshots/stage_c_close-period_1280.png)

# Chương 5. Đánh giá

## 5.1 Kiểm thử chức năng và phi chức năng

Bảng test UC được tạo từ `docs/report/test_cases.yaml` và JUnit tại `docs/generated/test_report.md`; trạng thái chưa chạy hoặc chưa tự động hóa không tính Pass. Kiểm thử phi chức năng gồm cô lập dữ liệu, bảo mật API, tính bất biến, responsive và thời gian endpoint. Phép đo hiệu năng hiện dùng TestClient trong tiến trình; chưa phải benchmark qua mạng.

## 5.2 Đánh giá mô hình và cảnh báo

Tại mốc ngày 20 của S0, bảng dưới đây lấy WAPE trực tiếp từ `reproduction.json`; chi phí k=3 cùng nguồn. Các kết quả **chỉ áp dụng cho các kịch bản đã tạo**. Không diễn giải một chênh lệch điểm là ưu thế nếu CI cặp tương ứng còn chứa 0.

| Mô hình hoặc chính sách | WAPE ngày 20 | Chi phí k=3 | Nguồn trong `reproduction.json` |
|---|---:|---:|---|
| LR | `5.49%` | `0.215` | `/wape/lr/2`; `/alerts/3/lr/cost` |
| RF | `5.59%` | `0.224` | `/wape/rf/2`; `/alerts/3/rf/cost` |
| XGBoost | `5.75%` | `0.231` | `/wape/xgb/2`; `/alerts/3/xgb/cost` |
| Luôn cảnh báo | — | `0.655` | `/alerts/3/always/cost` |
| Không bao giờ cảnh báo | — | `1.035` | `/alerts/3/never/cost` |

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

# Tổng hợp E4 tại σ = 0,12

Nguồn: `artifacts/results/e4_robustness.json`; trung bình ± độ lệch chuẩn qua seed, không phải khoảng tin cậy.

| Kịch bản | WAPE ngày 20 — LR | WAPE ngày 20 — RF | WAPE ngày 20 — XGB | Chi phí k=3 — LR | Chi phí k=3 — RF | Chi phí k=3 — XGB |
|---|---:|---:|---:|---:|---:|---:|
| S0 | 5.10% ± 0.19% | 5.18% ± 0.19% | 5.16% ± 0.20% | 0.195 ± 0.023 | 0.211 ± 0.025 | 0.208 ± 0.023 |
| S1 | 8.11% ± 0.42% | 6.32% ± 0.31% | 6.49% ± 0.34% | 0.243 ± 0.029 | 0.211 ± 0.023 | 0.207 ± 0.025 |
| S2 | 5.15% ± 0.20% | 5.22% ± 0.22% | 5.24% ± 0.21% | 0.194 ± 0.024 | 0.205 ± 0.025 | 0.206 ± 0.023 |
| S3 | 7.17% ± 0.38% | 7.22% ± 0.37% | 7.30% ± 0.37% | 0.288 ± 0.022 | 0.297 ± 0.027 | 0.300 ± 0.031 |

Các số được đọc từ `summary` cho σ=0,12; không gộp độ lệch chuẩn giữa các mức σ. Chi phí là hàm tổn thất của thực nghiệm, không phải chi phí tiền tệ thực tế.

# Kết luận và hướng phát triển

Đồ án đã xây dựng nguyên mẫu quản lý ngân sách có luồng dữ liệu từ kỳ và giao dịch tới dự báo, cảnh báo, quyết định, đóng kỳ và truy vết; phần nghiên cứu đánh giá các phương pháp trên bộ dữ liệu mô phỏng và một nguồn ngân hàng công khai. Kết luận được giới hạn bởi giao thức, dữ liệu và khoảng tin cậy đã báo cáo.

Hướng phát triển **đề xuất (chưa hiện thực)** gồm đánh giá với người dùng có đồng thuận, mở rộng kiểm thử dữ liệu, xác thực quy trình AS-IS, cân nhắc tích hợp nhập liệu có kiểm soát và đo KPI trong thử nghiệm. Chỉ xem xét lại mô hình sau quyết định mới và trước một thực nghiệm mới.

Đóng góp của đồ án là nối yêu cầu nghiệp vụ với kiểm soát dữ liệu, lịch sử bất biến, pipeline dự báo có thể tái lập và giao diện xem xét cảnh báo. Các quyết định mô hình/chính sách được khóa trước khi đánh giá; kết quả trái kỳ vọng được giữ nguyên và diễn giải theo bằng chứng. Kết luận phù hợp là nguyên mẫu được kiểm tra theo các luồng và môi trường đã mô tả, không phải giải pháp đã chứng minh hiệu quả ngoài thực tế.

Trước khi bàn giao cần hoàn tất thông tin hành chính và nguồn trích dẫn còn thiếu, đồng thời xác minh các cổng vận hành chưa chạy trên môi trường phù hợp. Tích hợp ngân hàng, triển khai nhiều instance, giám sát dài hạn và đo tác động kinh tế vẫn là đề xuất, chưa phải năng lực hiện có.

# Phụ lục

## Phụ lục: chỉ mục minh chứng

| Nội dung | Mã hoặc tài liệu nguồn |
|---|---|
| Đặc tả luồng chính, phụ và ngoại lệ của 10 use case | UC01–UC10 trong `docs/report/sections/uc_specs.md` |
| Mô hình dữ liệu và định nghĩa 86 cột | `docs/report/generated/erd.puml`, `data_dictionary.md` |
| Liên kết yêu cầu đến hiện thực và kiểm thử | `docs/generated/requirements_traceability.md` |
| Kết quả test theo JUnit của lần dựng báo cáo | `docs/generated/test_report.md`, `test_summary.json` |
| API và sơ đồ triển khai chi tiết | `docs/api.md`, `docs/report/diagrams/` |
| Số liệu nghiên cứu và nguồn từng giá trị | `docs/generated/NUMBERS.json`, `artifacts/results/` |

Các tài liệu chi tiết được lưu cùng mã nguồn và có thể truy xuất khi phản biện. Bảng này là chỉ mục, không thay thế bằng chứng kiểm thử thực chạy. Phạm vi tài liệu nộp kèm báo cáo Word cần được xác định khi nhóm cung cấp yêu cầu về sản phẩm thứ hai.

# Tài liệu tham khảo

[1] Object Management Group. Unified Modeling Language (UML), Version 2.5.1. https://www.omg.org/spec/UML/2.5.1/PDF.
[2] Object Management Group. Business Process Model and Notation (BPMN), Version 2.0. https://www.omg.org/spec/BPMN/2.0/About-BPMN.
[3] Hyndman, R. J., & Koehler, A. B. (2006). Another look at measures of forecast accuracy. International Journal of Forecasting, 22(4), 679–688. https://doi.org/10.1016/j.ijforecast.2006.03.001.
[4] Brier, G. W. (1950). Verification of forecasts expressed in terms of probability. Monthly Weather Review, 78(1), 1–3. https://doi.org/10.1175/1520-0493(1950)078%3C0001:VOFEIT%3E2.0.CO;2.
[5] Breiman, L. (2001). Random Forests. Machine Learning, 45, 5–32. https://doi.org/10.1023/A:1010933404324.
[6] Chen, T., & Guestrin, C. (2016). XGBoost: A Scalable Tree Boosting System. Proceedings of KDD 2016, 785–794. https://doi.org/10.1145/2939672.2939785.
[7] Guo, C., Pleiss, G., Sun, Y., & Weinberger, K. Q. (2017). On Calibration of Modern Neural Networks. Proceedings of ICML 2017, PMLR 70, 1321–1330. https://proceedings.mlr.press/v70/guo17a.html.
[8] Angelopoulos, A. N., & Bates, S. (2021). A Gentle Introduction to Conformal Prediction and Distribution-Free Uncertainty Quantification. arXiv:2107.07511. https://arxiv.org/abs/2107.07511.
