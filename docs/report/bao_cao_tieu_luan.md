<!-- Exported from docs/report/Bao_cao_tieu_luan.docx; tables retained and figures linked relatively. -->



TODO

TODO

TODO

TODO

TODO

Hệ thống quản lý ngân sách có cảnh báo sớm nguy cơ vượt hạn mức

TODO

# Kế hoạch chi tiết theo tuần

# Kế hoạch chi tiết theo tuần

Sinh từ ngày và chủ đề commit trong Git; một tuần không đồng nghĩa với mức hoàn thành cá nhân.

| Tuần (ISO, theo Git) | Công việc ghi trong commit | Thành viên thực hiện | Mức độ hoàn thành | Nhận xét GVHD |
| --- | --- | --- | --- | --- |
| 2026-W47 | data(research): record P2 quick results and figures; docs: preserve E4 timing provenance and clarify audit status; docs: record P2 decisions audit and measured findings; fix(research): allow explicit E4 checkpoint recomputation; feat(research): add P2 scenarios calibration and resumable grid; docs: record P1 environment baseline and D1 evidence; docs: document P1 reproduction commands; test: cover P1 parity, leakage and sensitivity; feat(research): diagnose notebook parity and record environment drift; docs: lock P1 drift decision rules before diagnosis; WIP: reproduction FAIL (xgb counts); docs: explain Windows setup and dependency verification; fix(core): unify project tasks for Windows; chore: archive prompt bundle and track web layout; docs: extract rules and audit source inconsistencies; feat(core): scaffold P0 tooling and checks; fix(core): preserve legacy bytes in git; chore: preserve original project sources | TODO | TODO | TODO |
| 2026-W48 | docs(p7): record S3 progress; docs(p7): specify use cases and core classes; docs(p7): record S2 progress; docs(p7): add remaining report diagrams; docs(p7): initialize execution progress; docs(p7): add print-ready diagram renderer; test(p7): verify diagram source trace; docs(p7): rendered diagrams (lot 1); docs(p7): trace diagram elements to sources; docs(p7): add sequence diagrams; docs(p7): add use case and activity diagrams; docs(p7): test report with real e2e run (25 pass); fix(p7): probe chromium and retain failed test reports; style(p7): ruff format decision index script; fix(p7): satisfy report tooling checks; docs(p7): guide class diagram scope; docs(p7): add project docs and decision index; docs(p7): build UC test report from JUnit; docs(p7): generate AST code inventory; test(p7): validate column description sources; docs(p7): document schema columns and validate counts; docs(p7): generate schema dictionary and ERD; docs(p7): generate traceable report inputs; build(p7): declare report tooling dependencies; docs(p7): lock report structure and metadata; docs: P7 report prompt and teacher template; feat(p6): package app and verify stage C; test: make security log assertion independent of pytest capture; feat(app): harden P6 stage B transport and authentication; docs: lock P6 stage B security choices; feat(ci): add P6 stage A quality gates; test(core): enforce typed research and generated traceability; test(e2e): wait for registration route before typing; docs: P6 prompt with stage plan; merge p5: frontend dashboard; feat(web): complete P5 stage C lab and demo experience; fix(app): migrate database before run and check startup schema; test(web): verify P5 stage B flows in Chromium; feat(web): add P5 stage B business views; test(web): verify P5 stage A in Chromium; feat(web): build P5 stage A dashboard; docs: decide P5 stage A dashboard data boundaries; docs: P5 prompt with stage plan; merge p4: FastAPI backend; docs: document P4 API and environment; test: cover P4 stage C demo login and lab exposure; feat(app): run P4 demo flow against real HTTP and SQLite; docs: lock P4 stage C demo flow choices; test: reject invalid tokens on demo advance; test: audit P4 stage B route isolation and security; fix(app): require production JWT secret and limit request bodies; test: cover P4 stage B API and legacy behavior; feat(app): add authenticated budget services and API; docs: lock P4 stage B API boundaries; test: strengthen P4 stage A invariants; feat(core): add P4 stage A schema and pure domain; docs: lock P4 stage A domain defaults; merge p3: external validation on Berka; docs: P4 prompt with stage plan; docs(research): report Berka baselines and transfer limits; feat(research): add Berka baselines and distribution audit; data(research): record Berka T1 T2 and margin sensitivity; docs: lock Berka debit labels years and training floor; feat(research): inspect Berka source before modeling; test: cover Berka calendar-year split on fixture; docs: record unavailable Berka data and manual validation path; feat(research): add offline Berka adapter and P3 fixture tests; docs: lock P3 Berka design before data and results; merge p2: research extensions; docs: qualify seed evidence and report E7 coverage; data(research): record E7 outside S0 interval coverage; fix(research): allow direct E7 script execution; feat(research): audit frozen active interval coverage outside S0; docs: lock E7 frozen model coverage audit; docs: report full P2c grid selection and interval evidence; chore(data): omit E4 worker probe logs; data(experiments): record full E4 E5 E6 P2c results; feat(core): use accepted normalized LR intervals in active forecast; feat(experiments): add locked P2c seed and interval analyses; fix(research): read E4 worker exit codes on Windows; fix(research): reject mixed E4 provenance without rerunning cells; docs: define E4 checkpoint provenance across P2c; docs: lock P2c seed and interval criteria before E4; data(research): record pending theta policy recommendation; fix(research): state default theta while E4 remains pending; data(research): record P2b quick and E1 multiseed results; docs: report P2b evidence and remaining E4 cells; feat(research): summarize paired MAE across E1 seeds; test(research): cover P2b checkpoints and day-25 uncertainty; feat(research): add P2b paired policy and multiseed diagnostics; style: ruff format e3/e4; docs: lock P2b alert policy selection rule | TODO | TODO | TODO |

*Bảng Cập nhật trường trong Word. Tuần (ISO, theo Git)*

# Mục lục

Cập nhật trường trong Word

# Danh mục hình

Cập nhật trường trong Word

# Danh mục bảng

Cập nhật trường trong Word

# Mở đầu

## Bối cảnh và lý do chọn đề tài

Quản lý ngân sách cá nhân thường cần kết hợp xác định hạn mức, ghi nhận giao dịch, theo dõi khoản đã chi và quyết định khi có nguy cơ vượt mức. Khi dữ liệu phân tán giữa ghi chép thủ công và ứng dụng, việc nhận ra xu hướng chi vượt có thể phụ thuộc vào tần suất người dùng tự kiểm tra. Mô tả quy trình hiện tại trong tài liệu gốc được ghi là giả thuyết, chưa được khảo sát thực địa.

Đề tài được chọn để vận dụng phân tích quy trình và xây dựng một nguyên mẫu hệ thống thông tin hỗ trợ vận hành, đồng thời đánh giá dự báo tổng chi trên dữ liệu mô phỏng. Kết quả mô phỏng **chỉ áp dụng cho các kịch bản đã tạo**.

## Mục tiêu theo chuẩn đầu ra

- **LO1:** mô tả quy trình vận hành, chuyển giao và tích hợp hệ thống thông tin.

- **LO2:** vận dụng dashboard, dữ liệu và dự báo để hỗ trợ quyết định.

- **LO3:** đề xuất cách phát triển và quản lý vận hành; lợi ích chuyển đổi số mới là kỳ vọng cần đo, chưa được đo trong nghiên cứu này.

## Phạm vi và phương pháp

Sản phẩm là ứng dụng web FastAPI, SQLite và JavaScript thuần; nghiên cứu gồm dự báo/cảnh báo trên các kịch bản mô phỏng và kiểm chứng ngoại suy bằng dữ liệu dòng tiền ra tài khoản ngân hàng Berka. Berka không phải dữ liệu chi tiêu hộ gia đình có phân loại. Phương pháp gồm phân tích tài liệu, mô hình hóa nghiệp vụ, phát triển nguyên mẫu, kiểm thử tự động và so sánh mô hình theo giao thức đã khóa.

## Bố cục

Chương 1 nêu bài toán và yêu cầu; Chương 2 mô hình hóa; Chương 3 trình bày giải pháp và vận hành; Chương 4 mô tả hiện thực; Chương 5 đánh giá và giới hạn. Phụ lục chứa đặc tả chi tiết, từ điển dữ liệu, test case và API; theo xác nhận của giảng viên, phụ lục không tính vào giới hạn 15–25 trang nội dung chính.

## Phương pháp thực hiện

Đồ án kết hợp phân tích nghiệp vụ, thiết kế phần mềm và thực nghiệm dự báo. Phần nghiệp vụ bắt đầu từ bộ quy tắc BR và use case, sau đó lần theo chúng tới router, service, domain, lược đồ dữ liệu và kiểm thử. Phần này trả lời câu hỏi hệ thống cần bảo vệ dữ liệu và ghi nhận quyết định như thế nào; không dùng kết quả mô hình để suy ngược yêu cầu.

Phần nghiên cứu dùng bộ sinh có seed và cấu hình tường minh. Dữ liệu được chia theo thời gian thành train, validation và test; validation dành cho hiệu chuẩn/chọn ngưỡng, còn test chỉ dùng để chấm phương án đã khóa. Các kịch bản mô phỏng chạy theo lưới đã định, có checkpoint để tiếp tục. So sánh cặp giữ cùng seed, hộ, mốc và tập test để tránh nhầm khác biệt tập dữ liệu với khác biệt thuật toán. Kết quả báo riêng trung bình, độ phân tán, CI bootstrap theo hộ và, khi có, phân tích bootstrap theo seed.

Berka được xử lý như phép kiểm tra ngoại suy có giới hạn. Chia tập theo năm lịch và đặt sàn chi từ giai đoạn huấn luyện trước khi xem kết quả. Kết quả chỉ mô tả những tài khoản, năm và phép đo đã chạy; không dùng nó để khẳng định hiệu quả cho hộ gia đình hay thay quyết định mô hình đã khóa. Các quyết định trước khi xem kết quả được lưu trong docs/decisions/; sai khác lịch sử giữ ở docs/audit/INCONSISTENCIES.md.

## Phạm vi và sản phẩm bàn giao

Phạm vi phần mềm gồm tài khoản, kỳ ngân sách, hạn mức có phiên bản, giao dịch, dự báo theo mốc, cảnh báo, quyết định, đóng kỳ, đối chiếu và truy vết. Phạm vi nghiên cứu gồm dự báo tổng chi cuối tháng và đánh giá cảnh báo trong mô phỏng cùng phép thử Berka. Nhập CSV hoặc kết nối trực tiếp ngân hàng/ví chưa hiện thực; không đưa các chức năng đó vào tuyên bố bàn giao.

Sản phẩm bàn giao là mã nguồn, migration, test, JSON kết quả, sơ đồ có truy vết, bản Word nháp và slide. Bản Word còn placeholder cá nhân và tham khảo chưa xác minh nên chưa phải bản nộp cuối. Tệp được sinh không thay thế bước rà soát của nhóm: cần xác nhận dữ liệu hành chính, nguồn trích dẫn, mục lục và sự phù hợp với yêu cầu lớp học.

# Chương 1. Phân tích yêu cầu

## 1.1 Mục đích, phạm vi và bài toán

Hệ thống quản lý kỳ ngân sách theo tháng, hạn mức có phiên bản, giao dịch và thời điểm nhập, dự báo ở các mốc, cảnh báo có giải thích, quyết định người dùng, đóng kỳ và truy vết. Mục tiêu là hỗ trợ theo dõi và ra quyết định; nghiên cứu không đo thay đổi hành vi, hiệu quả kinh tế hay hiệu quả trên hộ thực tế.

## 1.2 Cơ sở lý thuyết và công việc liên quan

Mô hình hóa quy trình giúp xác định vai trò, luồng dữ liệu và điểm kiểm soát. UML dùng để mô tả use case, trạng thái, tương tác và cấu trúc; BPMN-style biểu diễn công việc theo làn. WAPE tổng hợp sai số tuyệt đối có trọng số theo tổng thực tế; Brier score đánh giá xác suất nhị phân; ECE mô tả sai lệch hiệu chuẩn theo nhóm xác suất. Khoảng conformal tạo khoảng dự báo từ phân vị phần dư hiệu chuẩn. Các khái niệm này được dùng như công cụ mô tả và đánh giá, không bảo đảm kết quả trên môi trường khác.

## 1.3 Hiện trạng và quy trình đề xuất

AS-IS trong tài liệu gốc giả định người quản lý tự dự tính thu nhập, chia hạn mức bằng sổ tay/bảng tính/ứng dụng ngân hàng hoặc ví, ghi khoản chi khi nhớ hoặc có thông báo, rồi định kỳ cộng tổng. Khả năng phát hiện vượt phụ thuộc tần suất tự kiểm tra. Mô tả chưa được xác thực bằng khảo sát hay phỏng vấn.

TO-BE: mở kỳ và đặt hạn mức → nhập giao dịch → dự báo tại mốc → cảnh báo khi điều kiện đạt → người dùng quyết định → đóng kỳ → đối chiếu và truy vết. Ranh giới người–quy trình–công nghệ thể hiện trong sơ đồ BPMN-style và DFD tại docs/report/diagrams/.

## 1.4 Yêu cầu chức năng

Mười use case bao gồm đặt hạn mức, ghi/sửa giao dịch, quản lý nhóm chi, xem tổng quan/dự báo, xử lý cảnh báo, rà soát giao dịch, đóng kỳ/đối chiếu và xem lịch sử. Ma trận yêu cầu–use case nằm trong docs/rules/UC.md; test tham chiếu ở docs/report/test_cases.yaml.

## 1.5 Yêu cầu phi chức năng

Ứng dụng cần cô lập dữ liệu theo chủ sở hữu, ghi tiền bằng số nguyên VND, bảo toàn lịch sử bất biến ở các bảng chỉ-thêm-dòng, không dùng dữ liệu nhập sau ngày mốc cho dự báo quá khứ, và cung cấp khả năng tái lập kết quả. Các phép đo cục bộ chỉ được mô tả theo môi trường và cách đo thực tế.

## 1.6 Quy tắc và chức năng phức tạp

Mười chín quy tắc BR01–BR19 được định nghĩa trong docs/rules/BR.md. Luồng phức tạp tập trung ở dự báo theo mốc, kiểm tra as-of, ngưỡng cảnh báo, điều kiện phát lại, quyết định có lý do, phiên bản hạn mức và đối chiếu hai định nghĩa “vượt”. Ma trận quy tắc–mã–test là docs/traceability.md.

## 1.7 Cơ sở lý thuyết và cách dùng trong đề tài

UML được dùng để mô tả tương tác, luồng hoạt động, trạng thái và cấu trúc. Sơ đồ không thay thế đặc tả bằng chữ: mỗi thành phần quan trọng được gắn nguồn trong docs/report/diagram_trace.md. Các service và router được vẽ như module vì mã hiện thực chúng bằng hàm; sơ đồ lớp chỉ dùng lớp ORM, domain và schema thực có. BPMN-style diễn đạt công việc theo làn, không tuyên bố đây là mô hình được kiểm định bằng một bộ máy thực thi.

Dự báo là phép ước lượng tổng chi cuối kỳ từ dữ liệu quan sát đến một mốc. Tại mốc d, hệ thống tạo tập giao dịch đủ điều kiện theo cả ngày giao dịch và ngày nhập. Chỉ dùng ngày giao dịch sẽ đưa khoản nhập trễ ngược về quá khứ; BR06 cấm việc đó. Đặc trưng và bộ chia tập phải bảo toàn điều kiện này, nên tính đúng phụ thuộc cả pipeline dữ liệu chứ không chỉ bộ ước lượng.

WAPE biểu diễn tổng sai số tuyệt đối tương đối trên tổng giá trị thực. Chỉ số phù hợp để mô tả sai số tổng hợp nhưng có thể che khuất sai số lớn ở một nhóm nhỏ. Vì thế báo cáo không diễn giải WAPE như độ chính xác cho từng tài khoản và đọc cùng MAE, chi phí cảnh báo, độ phủ cùng khoảng bất định. Brier score tính sai số bình phương của xác suất nhị phân; ECE gom dự báo thành nhóm để tóm tắt chênh lệch xác suất ước lượng và tần suất quan sát. ECE phụ thuộc cách chia nhóm và không chứng minh hiệu chuẩn ở mọi phân khúc.

Conformal tạo biên dự báo từ phân vị sai số validation. Bản chuẩn hóa điều chỉnh thang sai số theo mức dự báo để xem liệu độ phủ ở vùng chi cao có cải thiện hay không. Đây là phép đánh giá đã khóa, không bảo đảm mọi phân nhóm đều đạt độ phủ danh nghĩa. Việc dùng validation để fit thang sai số và chọn phân vị là giới hạn cần nêu; test không được dùng để chỉnh khoảng.

## 1.8 Hiện trạng nghiệp vụ và vấn đề cần giải quyết

Quy trình thủ công giả định người quản lý tự ghi nhận khoản thu chi, cộng dồn và so với hạn mức khi có thời gian. Khi cập nhật bị trễ hoặc không đều, tổng đang theo dõi có thể không phản ánh đầy đủ giao dịch đã xảy ra. Một lần so sánh cuối tháng chỉ phát hiện kết quả sau khi phần lớn cơ hội điều chỉnh đã qua. Đây là mô tả AS-IS rút ra từ tài liệu gốc và được đánh dấu giả định; nhóm chưa thực hiện khảo sát hay phỏng vấn để xác nhận tần suất của hành vi đó.

Quy trình đề xuất đưa thời điểm nhập thành dữ liệu riêng, hiển thị số liệu tích lũy và dự báo tại mốc, rồi lưu quyết định cùng lý do. Nó tạo chuỗi bằng chứng để người dùng kiểm tra khoản nào đã được tính, dự báo nào đã phát sinh, phiên bản hạn mức nào có hiệu lực và cảnh báo được xử lý ra sao. Hệ thống không tự thay người dùng quyết định cắt giảm khoản chi.

## 1.9 Yêu cầu và tiêu chí chất lượng

Yêu cầu chức năng được nhóm thành ghi nhận và sửa giao dịch, thiết lập hạn mức, xem tổng quan, xử lý cảnh báo, rà soát khoản bất thường, đóng kỳ và truy vết. Các luồng chính, phụ, ngoại lệ nằm trong đặc tả use case; ánh xạ test cụ thể ở docs/report/test_cases.yaml. Phần này không xem một endpoint tồn tại là bằng chứng yêu cầu đã được đáp ứng: trạng thái phải gắn với test chạy được hoặc ghi chưa tự động hóa.

Yêu cầu phi chức năng gồm cô lập theo chủ sở hữu, bất biến lịch sử, chống rò rỉ tương lai, xử lý lỗi không tiết lộ stack trace, giới hạn kích thước request, tái lập và vận hành trên Windows. Tiền được lưu bằng số nguyên đồng; phép tính thống kê có thể dùng số thực nhưng cần làm tròn/định dạng ở ranh giới hiển thị. Đường dẫn hướng dẫn là tương đối để clone ở thư mục khác.

Các yêu cầu chất lượng được kiểm tra ở nhiều lớp. Hàm domain thuần cho phép kiểm tra quy tắc độc lập web; trigger cơ sở dữ liệu ngăn đường ghi trực tiếp vi phạm bảng chỉ-thêm-dòng; test API kiểm tra xác thực và quyền sở hữu; test trình duyệt xem luồng giao diện. Đây là các mức bổ trợ: test trong tiến trình không thay cho đo tải qua mạng hoặc kiểm thử vận hành ở môi trường sản xuất.

## 1.10 Quy tắc nghiệp vụ và chức năng phức tạp

Bộ quy tắc BR xác định quyền sở hữu, tính hợp lệ, cách giữ lịch sử và cách tính cảnh báo. BR06 bảo đảm as-of; quy tắc hạn mức và quyết định tạo phiên bản/bản ghi mới; BR11–BR15 điều khiển ngưỡng và xử lý cảnh báo; BR18 giữ riêng hai định nghĩa vượt; BR19 yêu cầu cô lập tài nguyên. Danh sách đầy đủ, điều kiện và mã test nằm ở docs/rules/BR.md và docs/traceability.md để phần tóm tắt này không thay thế nguồn chuẩn.

Chức năng phức tạp nhất nằm ở sự phối hợp giữa dữ liệu theo thời gian và hành động có hậu quả. Mỗi dự báo phải chụp đúng tập dữ liệu tại mốc và đúng phiên bản hạn mức. Cảnh báo phải giải thích căn cứ, tránh tạo bản trùng khi chạy lại, cho phép xác nhận/bác bỏ/hoãn theo quy tắc, và giữ nguyên lịch sử khi giao dịch được điều chỉnh. Đóng kỳ cần đối chiếu dự báo đã lưu với thực tế mà không viết lại dự báo cũ. Các trường hợp này được kiểm tra theo luồng thay vì chỉ kiểm tra phản hồi HTTP đơn lẻ.

# Chương 2. Mô hình hóa chức năng và cấu trúc

Use case diagram và các sơ đồ hoạt động/tuần tự biểu diễn UC01–UC10 cùng các luồng nhập giao dịch, dự báo–cảnh báo–quyết định, và đóng kỳ. Domain model trình bày khái niệm nghiệp vụ; class diagram lấy lớp thật từ ORM, domain, schema và gói service/router. Services/routers là module có hàm, không được mô hình hóa thành lớp nghiệp vụ giả.

Nguồn .puml, ảnh kết xuất và truy vết từng phần tử lần lượt ở docs/report/diagrams/, docs/report/figures/ và docs/report/diagram_trace.md. Đặc tả UC theo bảng mẫu nằm ở sections/uc_specs.md; UC không có đặc tả gốc được đánh dấu suy ra từ hiện thực.

## 2.1 Phạm vi tác nhân và use case

Tác nhân nghiệp vụ chính là chủ ngân sách đã đăng nhập. Use case tổ chức theo vòng đời kỳ: chuẩn bị hạn mức, ghi nhận khoản chi, theo dõi và dự báo, xử lý cảnh báo, đóng kỳ rồi tra cứu. Quan hệ include/extend chỉ giữ khi nguồn UC hoặc mã xác nhận; không thêm tác nhân độc lập để minh họa chức năng demo. Điều khiển demo được ghi chú là chỉ có khi cấu hình demo bật.

Sơ đồ use case phân biệt mục tiêu người dùng với bước nội bộ. Người dùng yêu cầu xem dự báo; hệ thống lấy giao dịch đủ điều kiện và phiên bản hạn mức rồi mới tính kết quả. Người dùng không gọi trực tiếp thành phần mô hình. Thao tác quyết định cảnh báo là mục tiêu riêng vì nó ghi trạng thái và có thể cần lý do, còn việc tạo forecast là một phần xử lý của hệ thống.

Đặc tả đầy đủ dùng cùng khung: mã/tên, mục đích, mô tả, tác nhân, tiền điều kiện, hậu điều kiện, luồng chính, luồng phụ và ngoại lệ. UC có tài liệu gốc được giữ theo nguồn; mục suy ra từ hiện thực chỉ nói điều mã và test hỗ trợ. Điều kiện trước/sau làm rõ trạng thái cần bảo toàn, chẳng hạn hạn mức mới không ghi đè bản cũ. Bảng đầy đủ ở phụ lục giúp phần thân dễ đọc mà vẫn giữ khả năng kiểm tra.

## 2.2 Luồng hoạt động nhập giao dịch

Luồng nhập bắt đầu từ dữ liệu người dùng và đi qua kiểm tra định dạng, quyền sở hữu, ngày giao dịch, thời điểm nhập và nghi trùng. Phát hiện nghi trùng là bước xác nhận chứ không phải từ chối mặc định: chủ ngân sách xem thông tin để quyết định có ghi tiếp hay không. Khi ghi, hệ thống tạo giao dịch có dấu thời gian nhập; chỉnh sửa sau đó tạo revision thay vì xóa dấu vết ban đầu.

Thời điểm nhập là yếu tố nghiệp vụ. Giao dịch có ngày giao dịch không sau mốc nhưng được nhập sau mốc không được làm thay đổi dự báo đã lập tại mốc đó. Sơ đồ biểu diễn entered_at song song với ngày nghiệp vụ, và test BR06 so sánh dự báo trước/sau khi thêm dữ liệu đến muộn. Rà soát khoản lớn theo BR16 là nhánh cần người dùng chú ý, không phải bằng chứng khoản đó sai.

## 2.3 Luồng dự báo, cảnh báo và quyết định

Khi đến một mốc, hệ thống lấy dữ liệu as-of, tổng hợp chi đã biết, lấy phiên bản hạn mức có hiệu lực và gọi pipeline dự báo. Dự báo gắn với kỳ, mốc và thời điểm tính để truy vết. Sau đó điều kiện ngưỡng theo cấu hình được áp dụng. Nếu chưa thỏa thì không tạo cảnh báo; nếu thỏa thì cảnh báo lưu giải thích để người dùng xem lại.

Trạng thái cảnh báo tách khỏi trạng thái quyết định. Người dùng có thể xác nhận, bác bỏ hoặc hoãn theo điều kiện đã định. Bác bỏ cần lý do; khi sửa dữ liệu hoặc hạn mức, hệ thống không sửa ngược cảnh báo đã phát sinh mà tạo lịch sử liên quan. Điều kiện phát lại được xử lý theo cấu hình, nhờ vậy lần chạy lại không tạo cảnh báo trùng nhưng thay đổi đủ điều kiện vẫn có thể được xét theo quy tắc.

## 2.4 Domain model và cấu trúc lớp

Domain model mô tả khái niệm như kỳ, giao dịch, hạn mức, dự báo, cảnh báo, quyết định và đối chiếu mà không gắn chúng với bảng SQL. Class diagram ở mức mã chỉ dùng lớp ORM, domain và schema thực có trong kiểm kê. Domain tập trung quy tắc thuần để kiểm tra độc lập; service điều phối truy vấn và giao dịch; router ánh xạ HTTP; schema kiểm tra dữ liệu vào/ra. Không tạo class giả cho module chỉ chứa hàm.

Các lớp domain có vai trò khác nhau: mô hình hóa số tiền và khoảng ngày, quy tắc ngưỡng, trạng thái cảnh báo, kết quả dự báo và đối chiếu. Bảng ORM giữ khóa, quan hệ, mặc định và ràng buộc SQLite. Schema API là hợp đồng qua biên ứng dụng, không phải bản sao domain. Danh sách thành phần và mô tả đúng theo docstring được sinh tại docs/report/code_inventory.md; lớp không có mô tả không được tự suy diễn.

## 2.5 Tương tác giữa giao diện và backend

Sequence diagram lần theo một yêu cầu qua giao diện JavaScript, router, service, domain và kho dữ liệu. Tên thông điệp phải ứng với hàm thật; phần chưa hiện thực được đánh dấu đề xuất. Mục đích là làm rõ nơi đặt quyết định nghiệp vụ và nơi lưu bằng chứng. Giao diện gửi dữ liệu và hiển thị; router xác thực hợp đồng; service xác định chủ sở hữu và điều phối; domain tính theo quy tắc; lớp dữ liệu thực thi truy vấn và ràng buộc.

Các luồng được mô hình hóa gồm tạo giao dịch, chạy dự báo, ra quyết định và đóng kỳ. Khi lỗi xảy ra, API trả mã và thông báo chung; log máy chủ giữ chi tiết kỹ thuật cần chẩn đoán. Giao diện xử lý lỗi bằng thông báo đọc được thay vì hiển thị stack trace. Sequence không thể hiện các tác vụ chưa có như nhập CSV hay tích hợp ngân hàng, trừ khi ghi nhãn đề xuất.

## 2.6 Cách đọc bộ sơ đồ

Sơ đồ hoạt động giải thích điều kiện và nhánh nghiệp vụ; sequence làm rõ thứ tự lời gọi; state diagram tập trung vòng đời; DFD phân biệt tiến trình, kho và luồng dữ liệu; class diagram gắn cấu trúc thực. ERD và data dictionary lấy từ metadata rồi đối chiếu migration. PlantUML nguồn được giữ cùng ảnh PNG để sửa được; diagram_trace.md là chỉ mục truy ngược từng phần tử về mã hoặc BR/UC.

Sơ đồ BPMN-style TO-BE thể hiện bàn giao giữa chủ ngân sách, giao diện và hệ thống. BPMN AS-IS lấy từ tài liệu cũ hoặc gắn rõ giả định ở phần không có chứng cứ. Gantt tách commit đã xảy ra khỏi roadmap đề xuất. Các quy ước này tránh biến hình minh họa thành bằng chứng cho quy trình hay tính năng chưa được xác nhận.

![Figure 1: 01_usecase](figures/01_usecase.png)

*Hình Cập nhật trường trong Word. Sơ đồ use case UC01–UC10*

![Figure 2: 02_activity_nhap_giao_dich](figures/02_activity_nhap_giao_dich.png)

*Hình Cập nhật trường trong Word. Luồng nhập giao dịch*

![Figure 3: 06_sequence_chay_du_bao_canh_bao](figures/06_sequence_chay_du_bao_canh_bao.png)

*Hình Cập nhật trường trong Word. Tương tác dự báo và cảnh báo*

![Figure 4: 08_sequence_dong_ky](figures/08_sequence_dong_ky.png)

*Hình Cập nhật trường trong Word. Tương tác đóng kỳ*

# Chương 3. Thiết kế và giải pháp

## 3.1 Kiến trúc và mô hình quyết định

Web gọi FastAPI router; router chuyển xử lý cho service; quy tắc thuần đặt trong app/domain/; SQLAlchemy lưu dữ liệu SQLite. Lõi khoa học src/ngansach/ dùng để tạo đặc trưng, huấn luyện/đánh giá và dự báo. Mô hình active là LR; chính sách cảnh báo sản phẩm là theta theo các quyết định đã khóa. Xác suất vượt được trình bày như thông tin tham khảo, không thay thế chính sách active.

## 3.2 Giao diện và dữ liệu

Giao diện gồm tổng quan, giao dịch, cảnh báo, đóng kỳ/đối chiếu, truy vết và Lab. Ảnh minh họa gốc ở docs/screenshots/. ERD được sinh từ metadata SQLAlchemy; từ điển 10 bảng và mô tả cột ở docs/report/generated/data_dictionary.md và docs/report/column_descriptions.yaml.

## 3.3 Vận hành, chuyển giao và tích hợp

Vận hành tháng: mở kỳ → nhập giao dịch → chạy dự báo ở mốc → xem cảnh báo/ra quyết định → đóng kỳ → đối chiếu → truy vết. RACI tối thiểu: chủ ngân sách chịu trách nhiệm nhập liệu và quyết định; hệ thống thực hiện kiểm tra, tính dự báo và lưu dấu vết; vai trò triển khai/bảo trì cần được phân công khi bàn giao.

KPI có thể tính từ log/đối chiếu gồm tỷ lệ kỳ có dữ liệu đầy đủ, tỷ lệ forecast được tạo đúng mốc, số báo sai/bỏ sót và độ trễ xử lý; giá trị KPI trên dữ liệu mô phỏng phải gắn nhãn mô phỏng. Giám sát/log nên theo dõi lỗi API, tình trạng migration, độ trễ và lỗi sinh dự báo, không ghi mật khẩu/token. REST API và mô hình dự báo là tích hợp hiện thực; nhập CSV hoặc kết nối ngân hàng/ví là **đề xuất (chưa hiện thực)**.

Chuyển giao gồm README, tasks.py, docs/api.md, quyết định, quy trình migration và kiểm kê giới hạn. Docker đã có cấu hình nhưng build/run chưa được xác nhận thực tế trong môi trường phát triển. Cơ chế cô lập người dùng và trigger bất biến đã có; các nghĩa vụ pháp lý cụ thể chưa được đánh giá.

## 3.5 Luồng dữ liệu và thành phần dự báo

Yêu cầu dự báo đi qua chuỗi có thứ tự: xác định người dùng và kỳ; truy vấn giao dịch thỏa as-of; tổng hợp khoản đã biết; chọn phiên bản hạn mức; dựng đặc trưng; gọi mô hình active; tính khoảng dự báo và điều kiện cảnh báo; lưu kết quả để tra cứu. Mỗi bước giữ khóa kỳ và mốc để kết quả truy về dữ liệu đầu vào. Nếu thiếu dữ liệu cần thiết hoặc kỳ không thuộc người dùng, hệ thống không thay bằng giá trị mặc định dễ gây hiểu lầm.

Mô hình được đánh giá trong repo không đồng nghĩa sản phẩm tự học lại khi chạy. active.json mô tả mô hình, chính sách và giới hạn được chọn; metadata cùng artifact được nạp bởi service. Quyết định mới về mô hình cần qua thực nghiệm và quyết định có phiên bản. Điều này tách tính ổn định vận hành khỏi việc thử nghiệm giả thuyết nghiên cứu.

Khoảng dự báo mô tả bất định của tổng chi, trong khi cảnh báo là hành động phân loại dựa trên điều kiện sản phẩm. Không nên xem hai thứ là một: dải rộng có thể cho thấy bất định cao nhưng không tự tạo quyết định; cảnh báo dựa trên ngưỡng cấu hình và có giải thích. UI cho xem đường tích lũy, dải khoảng và bảng dữ liệu để đối chiếu biểu đồ.

## 3.6 Thiết kế dữ liệu và toàn vẹn

ERD nguồn nằm trong docs/report/generated/erd.puml; từ điển ghi kiểu, ràng buộc, mặc định, khả năng NULL và mô tả dựa trên mã. Mô hình dữ liệu phân biệt kỳ ngân sách, phiên bản hạn mức, giao dịch, revision, dự báo, cảnh báo, quyết định và các bản ghi liên quan đến đối chiếu/truy vết. Quan hệ người sở hữu được giữ để mọi truy vấn có thể ràng buộc theo user_id. Migration là nguồn triển khai schema; metadata ORM là nguồn tài liệu, do đó số bảng và cột được đối chiếu với SQLite thật.

Ba nhóm bản ghi chỉ-thêm-dòng bảo vệ lịch sử. Service từ chối thao tác không hợp lệ sớm để trả lỗi phù hợp; trigger SQLite là lớp bảo vệ cuối nếu có đường ghi trực tiếp ngoài service. Migration mới phải tạo đủ trigger và có thể chạy từ DB rỗng; schema được kiểm tra đúng revision trước khi ứng dụng phục vụ yêu cầu. Dữ liệu thô Berka, DB và khóa môi trường không được đưa vào commit.

## 3.7 Vận hành, chuyển giao và tích hợp

Đường chạy phát triển chuẩn là tạo venv, setup, rồi chạy tác vụ trong scripts/tasks.py. Lệnh run thực hiện Alembic upgrade trước Uvicorn và in DB đang migrate; khi schema không ở head nếu bỏ qua đường run, ứng dụng dừng với hướng dẫn rõ thay vì âm thầm gọi create_all. Máy sạch cần nguồn pip khả dụng khi setup, nhưng sau khi cài, luồng demo không cần gọi dịch vụ bên ngoài.

Chuyển giao gồm hướng dẫn PowerShell, .env.example, API, lệnh migration, quy trình test, tài liệu an ninh, sơ đồ và artifact kết quả. Chức năng demo chỉ hiển thị khi DEMO_MODE bật. Dữ liệu demo được đánh nhãn mô phỏng; nút khôi phục cần xác nhận và đưa trạng thái ban đầu trở lại. Người trình bày cần tách thao tác demo khỏi bằng chứng nghiên cứu để tránh nhầm seed minh họa với đại diện người dùng.

Tích hợp ngân hàng, ví, import CSV và thông báo ngoài ứng dụng chưa hiện thực. Một tích hợp tương lai cần xác định quyền truy cập, định dạng, xử lý trùng, thời điểm nhập, thu hồi đồng thuận, mã hóa và ứng phó sự cố. Những yêu cầu này chưa được kiểm chứng trong đồ án nên chỉ nằm trong roadmap.

## 3.8 Trách nhiệm, KPI và riêng tư

Ma trận trách nhiệm vận hành cần tách người dùng, người quản trị kỹ thuật và nhóm phát triển. Chủ ngân sách chịu trách nhiệm nhập/duyệt dữ liệu và quyết định; phần mềm hỗ trợ tính toán, lưu dấu vết, không ra lệnh thay người dùng. Người quản trị chịu trách nhiệm sao lưu, migration, khóa môi trường và giám sát lỗi. Đây là phân công đề xuất cho bàn giao, cần nhóm xác nhận trước khi áp dụng ở tổ chức thật.

KPI có thể theo dõi từ log gồm kỳ có dữ liệu đầy đủ, forecast được tạo đúng mốc, cảnh báo được phản hồi và lỗi sinh dự báo. Chỉ số báo sai/bỏ sót thuộc đánh giá sau khi có nhãn kết quả; không lấy số lượng API request làm bằng chứng giảm vượt hạn mức. KPI chạy trên demo hoặc dữ liệu mô phỏng phải gắn nhãn tương ứng. Chưa có số đo vận hành dài hạn hay đánh giá thay đổi hành vi.

Quyền riêng tư được hỗ trợ bằng cô lập người dùng, không đưa bí mật vào repo, giảm dữ liệu log và giới hạn endpoint demo theo cấu hình. Tuy vậy, chưa có đánh giá pháp lý hoặc phân tích tác động dữ liệu cá nhân. Trước khi triển khai thật cần xác định mục đích, thời hạn lưu, quy trình xóa/tải dữ liệu, quyền truy cập nội bộ và ứng phó sự cố.

![Figure 5: 10_class_diagram](figures/10_class_diagram.png)

*Hình Cập nhật trường trong Word. Cấu trúc lớp và module*

![Figure 6: 13_dfd_muc0](figures/13_dfd_muc0.png)

*Hình Cập nhật trường trong Word. DFD mức 0*

![Figure 7: 16_bpmn_to_be](figures/16_bpmn_to_be.png)

*Hình Cập nhật trường trong Word. Quy trình BPMN-style đề xuất*

![Figure 8: 18_trien_khai_docker](figures/18_trien_khai_docker.png)

*Hình Cập nhật trường trong Word. Mô hình triển khai Docker (chưa xác nhận chạy)*

# Chương 4. Hiện thực

Ứng dụng sử dụng Python/FastAPI, SQLAlchemy, Alembic, SQLite và frontend HTML/JavaScript ES modules không có bước build. Các phiên bản lấy từ pyproject.toml. API xác thực người dùng, lọc dữ liệu theo chủ sở hữu; logic quy tắc thuần đặt trong app/domain/. Migration tạo schema và trigger chỉ-thêm-dòng. Mô hình active được nạp từ artifact đã chọn; dự báo lưu snapshot để cảnh báo và đối chiếu không viết lại kết quả lịch sử.

Lệnh thống nhất nằm trong scripts/tasks.py; CI định nghĩa kiểm tra tự động. Cách chạy, biến môi trường và giới hạn môi trường được mô tả trong README và docs/security.md. Việc Docker chưa chạy thành công phải được giữ đúng trạng thái, không suy ra từ việc file cấu hình tồn tại.

## 4.1 Công nghệ và tổ chức mã

Backend dùng Python, FastAPI, SQLAlchemy và SQLite; migration được điều khiển qua Alembic. Frontend là HTML và JavaScript ES modules thuần, không cần bước build. Phần mô hình dùng thư viện khoa học được khai báo ở pyproject.toml; môi trường phải theo cấu hình dự án để so sánh thực nghiệm có thể tái lập. Phiên bản thực tế được xác nhận từ venv, không lấy từ trí nhớ hoặc tài liệu thứ cấp.

Mã chia theo trách nhiệm. app/routers/ khai báo HTTP và xác thực; app/services/ điều phối nghiệp vụ và truy vấn; app/domain/ giữ tính toán và quy tắc thuần; app/schemas/ định nghĩa hợp đồng request/response; app/db/ giữ model và session. src/ngansach/ là lõi nghiên cứu dùng lại đặc trưng, mô hình và chấm điểm. Kiểm kê AST ở docs/report/code_inventory.md là chỉ mục tên thật; thành phần không có docstring được đánh dấu rõ.

## 4.2 Cài đặt và khởi động

Trong PowerShell, người dùng tạo môi trường ảo, kích hoạt rồi gọi setup. Lệnh run qua tasks.py migrate DB cấu hình trước khi chạy Uvicorn. Khi DB chưa ở revision head nếu bỏ qua đường run, ứng dụng từ chối phục vụ và hướng dẫn nâng cấp schema. Cách này làm rõ trách nhiệm schema và tránh lỗi thiếu bảng xuất hiện muộn ở lần đăng ký đầu tiên.

Đối với demo, đặt DEMO_MODE=true trong phiên PowerShell, sau đó chạy scripts/tasks.py demo và dùng nút đăng nhập demo trên trang. Không dùng tài khoản hay dữ liệu thô cá nhân cho màn trình bày. Test trình duyệt cần Chromium Playwright sẵn; build báo cáo ghi trạng thái thăm dò trình duyệt thay vì tính test chưa chạy thành Pass.

## 4.3 Tự động hóa chất lượng và cấu hình

scripts/tasks.py là điểm vào cho lint, test nhanh, check, run, thực nghiệm, e2e và tạo báo cáo. check kết hợp Ruff, pytest nhanh, truy vết BR/UC và checksum legacy. report tái tạo bảng số, sơ đồ nếu công cụ sẵn, báo cáo test, Word nháp, slide và kiểm tra số trôi. Các lệnh độc lập vẫn gọi được để chẩn đoán từng bước.

Thông tin bí mật lấy từ môi trường; .env là tệp cục bộ và bị loại khỏi kiểm soát phiên bản. DEMO_MODE là cờ cho route và điều khiển demo. Cấu hình mốc, θ, chính sách và giới hạn huấn luyện có tên thay vì rải số trong mã. Thay đổi giá trị đã khóa cần quyết định mới và thực nghiệm mới, không chỉnh theo đầu ra thuận tiện.

## 4.4 Giới hạn hiện thực

Ứng dụng dùng SQLite và bộ đếm đăng nhập trong bộ nhớ tiến trình. Vì vậy chưa thể suy ra khả năng hoạt động nhiều instance, đồng bộ bộ đếm hay chịu lỗi cao. Dockerfile/Compose có cấu hình nhưng build và healthcheck chỉ được xác nhận khi thực sự chạy được daemon. Hướng dẫn giữ trạng thái chưa xác nhận này thay vì mô tả như kiểm thử thành công.

# Chương 5. Đánh giá

## 5.1 Kiểm thử chức năng và phi chức năng

Bảng test UC được tạo từ docs/report/test_cases.yaml và JUnit tại docs/generated/test_report.md; trạng thái chưa chạy hoặc chưa tự động hóa không tính Pass. Kiểm thử phi chức năng gồm cô lập dữ liệu, bảo mật API, tính bất biến, responsive và thời gian endpoint. Phép đo hiệu năng hiện dùng TestClient trong tiến trình; chưa phải benchmark qua mạng.

## 5.2 Đánh giá mô hình và cảnh báo

Trên S0 tại ngày 20, WAPE của LR là {{ n('rq1.s0.lr.wape20') }}, RF {{ n('rq1.s0.rf.wape20') }}, XGB {{ n('rq1.s0.xgb.wape20') }}. Chi phí cảnh báo k=3 của LR là {{ n('rq2.s0.lr.cost3') }}, RF {{ n('rq2.s0.rf.cost3') }}, XGB {{ n('rq2.s0.xgb.cost3') }}, so với luôn cảnh báo {{ n('rq2.s0.always.cost3') }} và không bao giờ cảnh báo {{ n('rq2.s0.never.cost3') }}. Các kết quả chỉ áp dụng cho kịch bản mô phỏng đã tạo; so sánh “tốt hơn” cần đọc CI cặp tương ứng.

Berka là dòng tiền ra tài khoản ngân hàng, giao dịch thưa, không có phân loại chi tiêu; hạn mức là ngân sách đại diện chứ không phải chi tiêu hộ gia đình. Trên Berka mô hình cây có kết quả tốt hơn LR trong một số phép đo, trong khi active vẫn là LR theo quyết định 012. So sánh chuyển giao và độ phủ được báo cáo ở docs/generated/external_validation.md; không khái quát sang hộ gia đình.

## 5.3 Giới hạn và mối đe dọa tính hợp lệ

Kịch bản mô phỏng không đại diện mọi hành vi. Dữ liệu Berka thuộc tài khoản ngân hàng Séc lịch sử, giao dịch thưa và không phân loại. Quy trình AS-IS là giả thuyết tài liệu. Khoảng tin cậy, cỡ mẫu, dịch chuyển phân phối, giới hạn đo bằng TestClient và các kiểm tra chưa chạy ảnh hưởng cách diễn giải. Không có bằng chứng về cải thiện hành vi hay lợi ích kinh tế.

## 5.4 Nguồn lực và kế hoạch

Kế hoạch theo tuần được sinh từ Git log; thông tin thành viên, mức độ hoàn thành cá nhân và nhận xét GVHD để placeholder tới khi nhóm cung cấp dữ liệu đã xác nhận.

## 5.5 Thiết kế và phạm vi kiểm thử

Test nhanh kiểm tra quy tắc domain, lược đồ, API, xác thực, cô lập người dùng, frontend helper và truy vết. Test e2e phụ thuộc Chromium; nếu thăm dò thật không mở được trình duyệt, kết quả được ghi “chưa chạy” cùng lý do. Test chưa chạy không được tính Pass. Danh mục UC và test_ref ở phụ lục được đối chiếu với node id pytest/e2e.

Kiểm thử cơ sở dữ liệu xác nhận trigger chặn UPDATE/DELETE ở ba nhóm bảng chỉ-thêm-dòng qua SQL trực tiếp, đồng thời đảm bảo INSERT hợp lệ. Test migration tạo DB SQLite tạm, nâng cấp, xem sqlite_master và schema, rồi kiểm tra downgrade/upgrade. Test nghiệp vụ dùng ngày giao dịch và ngày nhập để chứng minh không rò rỉ tương lai. Test API bao phủ quyền sở hữu, lỗi xác thực, idempotency và lịch sử revision/decision.

Kiểm thử giao diện đánh giá bàn phím, thông báo lỗi, trạng thái demo, màn hình chính và responsive. Đây là kiểm tra chức năng trong trình duyệt cục bộ; chưa tương đương đánh giá khả năng tiếp cận có người dùng, ma trận thiết bị hay đo mạng thật. Hiệu năng dùng TestClient và được mô tả là thời gian trong tiến trình, không gọi là benchmark production.

## 5.6 Kết quả nghiên cứu và cách diễn giải

Trong E1, A1 không cải thiện LR so với A0 qua seed; XGB A2 có WAPE trung bình thấp hơn nhưng kiểm định dấu qua seed không ủng hộ kết luận vững. Vì vậy không diễn giải một seed hoặc một CI có điều kiện như bằng chứng phổ quát. A2 vẫn dùng trung bình chi gần đây làm mẫu số, nên không loại bỏ hoàn toàn thông tin hạn mức.

E4 hoàn tất lưới theo cấu hình và cho thấy hành vi phụ thuộc kịch bản: S1 có bằng chứng cây cải thiện WAPE; các kịch bản còn lại không cho ưu thế ổn định chung. Quyết định chọn mô hình dựa trên chi phí cảnh báo tại mức k đã định trước trên toàn lưới và ưu tiên mô hình đơn giản trong biên sai số chuẩn; chính sách theta được giữ vì xác suất không thỏa đầy đủ điều kiện CI đã khóa. Số lần thắng trên ô lưới là mô tả, không thay CI hộ hoặc kiểm định seed.

Ở E3, độ phủ nhìn chung gần mức danh nghĩa nhưng có thiếu phủ ở nhóm dự báo cao tại mốc cuối. Phân tích thập phân vị gợi ý sai số dị phương cùng bất định do cỡ nhóm; đây là chẩn đoán, không chứng minh một nguyên nhân duy nhất. Biến thể conformal chuẩn hóa vượt tiêu chí E6 đã định trước và được ghi trong cấu hình active, nhưng không bảo đảm độ phủ hình thức sau fit thang sai số/hiệu chuẩn và refit. E7 tiếp tục đo ngoài S0, không thay mô hình hay chính sách.

Trên Berka, đánh giá theo năm lịch là phép chuyển giao sang dòng tiền ra tài khoản ngân hàng, không phải kiểm định chi tiêu hộ. Kết quả cây tốt hơn LR trên một số phép đo là giới hạn đã biết và không làm thay đổi model active. Tiêu chí T2 so với T1 LR cần được đọc cùng chất lượng baseline T1; một so sánh tương đối với baseline yếu có thể lỏng. Số liệu theo margin, CI tài khoản và mô tả phân phối nằm ở docs/generated/external_validation.md cùng JSON nguồn.

## 5.7 Giá trị sử dụng, rủi ro và hiệu lực

Giá trị hiện có là nguyên mẫu có khả năng lưu lịch sử, đưa dự báo theo mốc vào luồng theo dõi và cho phép truy vết. Chưa có nghiên cứu người dùng chứng minh người dùng hiểu cảnh báo, phản hồi nhanh hơn hay giảm chi vượt. Chưa có thử nghiệm thực địa, đánh giá kinh tế, phân tích sai lệch nhân khẩu hoặc cam kết dịch vụ. Những tuyên bố này cần thiết kế đánh giá riêng.

Mối đe dọa đến tính hợp lệ gồm quy tắc bộ sinh mô phỏng, số seed hữu hạn, phiên bản thư viện, lựa chọn kịch bản, dịch chuyển giữa năm Berka, giao dịch thưa, quyết định về sàn và đặc trưng. Tái lập mã không loại bỏ giới hạn tính đại diện. Lưới seed giảm lệ thuộc một lần chạy nhưng không biến các kịch bản thành mẫu ngẫu nhiên của toàn bộ đời sống.

Về vận hành, các giới hạn chưa xác nhận gồm Docker daemon, pip-audit, job CI ngoài runner và nhiều worker. Bộ đếm đăng nhập theo tiến trình chưa dùng kho chia sẻ. Tài liệu tham khảo còn cờ chưa xác minh và metadata nhóm còn TODO. Đây là việc tồn đọng minh bạch, không được che bằng kết quả mô hình.

# Kết luận và hướng phát triển

Đồ án đã xây dựng nguyên mẫu quản lý ngân sách có luồng dữ liệu từ kỳ và giao dịch tới dự báo, cảnh báo, quyết định, đóng kỳ và truy vết; phần nghiên cứu đánh giá các phương pháp trên bộ dữ liệu mô phỏng và một nguồn ngân hàng công khai. Kết luận được giới hạn bởi giao thức, dữ liệu và khoảng tin cậy đã báo cáo.

Hướng phát triển **đề xuất (chưa hiện thực)**: đánh giá với người dùng có đồng thuận; mở rộng bộ kiểm thử dữ liệu; xác thực quy trình AS-IS; cân nhắc tích hợp nhập liệu có kiểm soát; đo KPI vận hành trong thử nghiệm; và xem xét lại mô hình chỉ theo quyết định mới, trước khi chạy thực nghiệm mới.

Đóng góp của đồ án là nối yêu cầu nghiệp vụ với kiểm soát dữ liệu, lịch sử bất biến, pipeline dự báo có thể tái lập và giao diện xem xét cảnh báo. Các quyết định mô hình/chính sách được khóa trước khi đánh giá; kết quả trái kỳ vọng được giữ nguyên và diễn giải theo bằng chứng. Kết luận phù hợp là nguyên mẫu được kiểm tra theo các luồng và môi trường đã mô tả, không phải giải pháp đã chứng minh hiệu quả ngoài thực tế.

Hướng tiếp theo là hoàn tất thông tin hành chính và trích dẫn, chạy các cổng chưa xác nhận trên môi trường triển khai, đánh giá với người dùng theo quy trình phù hợp, và chỉ xem xét thay đổi mô hình sau quyết định mới cùng dữ liệu/thiết kế được đăng ký trước. Tích hợp ngân hàng, triển khai nhiều instance, giám sát dài hạn và đo tác động kinh tế tiếp tục là đề xuất chứ chưa phải năng lực hiện có.

# Phụ lục

## Đặc tả use case

# Đặc tả use case

Các trường và thứ tự theo bảng đặc tả trong mẫu của giảng viên. UC01, UC02, UC07, UC09 theo đặc tả gốc tại docs/rules/UC.md; UC03–UC06, UC08, UC10 **suy ra từ hiện thực**, kèm nguồn mã/test. Tác nhân chính là chủ ngân sách đã đăng nhập, trừ thao tác công khai được ghi rõ.

### USE CASE 01: Đặt hoặc sửa hạn mức

| Thành phần | Nội dung |
| --- | --- |
| **Mô tả** | **Mục tiêu**: Tạo hạn mức tổng hoặc theo nhóm cho kỳ.<br>**Mô tả**: Lưu mỗi thay đổi thành phiên bản; không ghi đè lịch sử (BR01–BR04). |
| **Tiền điều kiện** | Đã đăng nhập; kỳ đang mở. |
| **Hậu điều kiện** | Phiên bản mới có hiệu lực; phiên bản trước còn truy vết. |
| **Actor chính** | Chủ ngân sách. |
| **Actor phụ** | Không |
| **Nguồn** | docs/rules/UC.md:UC01; app/services/period_service.py; tests/test_p4_stage_b_api.py::test_br01_br02_br03_period_limit_and_warning. |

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
| **Nguồn** | docs/rules/UC.md:UC02; app/services/tx_service.py:create_transaction; tests/test_p4_stage_b_api.py::test_br05_br06_br08_transaction_duplicate_force_and_as_of. |

#### Basic Flow

| Chủ ngân sách | Hệ thống |
| --- | --- |
| **1.** Nhập ngày, số tiền, loại, nhóm, phương thức |  |
|  | **2.** kiểm tra BR05 |
|  | **3.** lưu giao dịch cùng entered_at. |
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
| **Nguồn** | Suy ra từ hiện thực: app/services/tx_service.py:revise_transaction; tests/test_p4_stage_b_quality.py::test_br07_revision_delete_keeps_frozen_alert_and_closed_reason. |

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
|  | • Xóa tạo revision có is_deleted. |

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
| **Nguồn** | Suy ra từ hiện thực: app/services/category_service.py; tests/test_p4_stage_b_api.py::test_br19_cross_user_period_category_forecast_alert_is_404. |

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
| **Nguồn** | Suy ra từ hiện thực: app/routers/periods.py:overview; tests/e2e/test_smoke_stage_a.py::test_smoke_stage_a. |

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
| **Nguồn** | Suy ra từ hiện thực: app/services/forecast_service.py:run_forecast; tests/test_p4_stage_b_api.py::test_br10_fake_predictor_receives_as_of_features. |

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
| **Nguồn** | docs/rules/UC.md:UC07; app/services/alert_service.py:decide_alert; tests/test_p4_stage_a_domain.py::test_br14_reject_reason_and_adjusted_limit_required. |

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
| **Nguồn** | Suy ra từ hiện thực: app/services/tx_service.py:mark_reviewed; tests/test_p4_stage_a_domain.py::test_br16_review_is_advisory_and_needs_three_category_samples. |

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
| **Nguồn** | docs/rules/UC.md:UC09; app/services/close_service.py:close_period; tests/test_p4_stage_a_domain.py::test_br18_both_exceed_definitions_and_timely_alert. |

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
| **Nguồn** | Suy ra từ hiện thực: app/services/audit_service.py:period_audit; tests/e2e/test_smoke_stage_b.py::test_stage_b_transaction_decision_close_and_audit_flow. |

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
| --- | --- | --- | --- |
| BudgetPeriod | id:int; user_id:int; year:int; month:int; status:String(16); simulated_today:Date?; created_at:DateTime | Không có phương thức nghiệp vụ trong model | Tạo bởi period_service; chỉ tháng lịch hợp lệ (BR01). |
| TransactionRecord | id:int; period_id:int; category_id:int?; txn_date:Date; entered_at:DateTime; amount_vnd:int; kind:String(16); method:String(80); review_status:String(16) | Không có phương thức nghiệp vụ trong model | Ghi bởi tx_service.create_transaction; kiểm tra BR05/06/08/16. |
| Forecast | id:int; period_id:int; budget_limit_id:int; mark_day:int; data_as_of:Date; các giá trị VND int; p_exceed:Float?; method:String(80); confidence:String(32); details:JSON | Không có phương thức nghiệp vụ trong model | Snapshot do forecast_service.run_forecast, đặc trưng as-of (BR06, BR09–11). |
| Alert | id:int; period_id:int; forecast_id:int; budget_limit_id:int; status:String(16); issued_on:Date; các giá trị VND int; details:JSON | Không có phương thức nghiệp vụ trong model | Phát bởi alert_service.maybe_issue_alert; nội dung snapshot không viết lại (BR04, BR11–13). |

Các lớp domain và model còn lại được liệt kê tại Phụ lục B theo nguồn docs/report/code_inventory.md; chữ ? biểu thị cho phép NULL. Phần lớn ORM model chỉ chứa dữ liệu và không khai báo phương thức nghiệp vụ riêng.

## data dictionary

# Từ điển dữ liệu (SQLAlchemy metadata)

Đối chiếu bằng SQLite tạm sau alembic upgrade head.

## `user`

| Tên | Kiểu | Ràng buộc | Mặc định | NULL | Diễn giải |
| --- | --- | --- | --- | --- | --- |
| id | INTEGER | PK | — | Không | ??nh danh n?i b? ng??i d?ng. <br>Nguồn: app/db/models.py:User |
| email | VARCHAR(320) | UNIQUE | — | Không | ??a ch? email d?ng ?? ??ng nh?p; ph?i duy nh?t. <br>Nguồn: app/services/auth_service.py:register |
| password_hash | VARCHAR(255) | — | — | Không | B?n b?m m?t kh?u, kh?ng l?u m?t kh?u th?. <br>Nguồn: app/services/auth_service.py:register |
| created_at | DATETIME | — | <function utc_now at 0x0000020F86070400> | Không | Th?i ?i?m t?o ng??i d?ng theo UTC. <br>Nguồn: app/db/models.py:utc_now |

*Bảng Cập nhật trường trong Word. Tên*

## `budget_period`

| Tên | Kiểu | Ràng buộc | Mặc định | NULL | Diễn giải |
| --- | --- | --- | --- | --- | --- |
| id | INTEGER | PK | — | Không | ??nh danh k? ng?n s?ch. <br>Nguồn: app/db/models.py:BudgetPeriod |
| user_id | INTEGER | INDEX, FK → user.id | — | Không | Ng??i s? h?u k? ng?n s?ch. <br>Nguồn: app/services/period_service.py |
| year | INTEGER | CHECK ck_period_year | — | Không | N?m l?ch c?a k? ng?n s?ch. <br>Nguồn: app/domain/rules.py:month_bounds |
| month | INTEGER | CHECK ck_period_month | — | Không | Th?ng l?ch c?a k? ng?n s?ch, t? 1 ??n 12. <br>Nguồn: app/domain/rules.py:month_bounds |
| status | VARCHAR(16) | — | open | Không | Tr?ng th?i k?; m? t?o k? ? tr?ng th?i open v? ??ng k? th?nh closed. <br>Nguồn: app/services/period_service.py; app/services/close_service.py |
| simulated_today | DATE | — | — | Có | Ng?y hi?n t?i m? ph?ng c?a k? n?u ???c thi?t l?p. <br>Nguồn: app/db/models.py:BudgetPeriod |
| created_at | DATETIME | — | <function utc_now at 0x0000020F86071300> | Không | Th?i ?i?m t?o k? theo UTC. <br>Nguồn: app/db/models.py:utc_now |

*Bảng Cập nhật trường trong Word. Tên*

## `category`

| Tên | Kiểu | Ràng buộc | Mặc định | NULL | Diễn giải |
| --- | --- | --- | --- | --- | --- |
| id | INTEGER | PK | — | Không | ??nh danh nh?m chi. <br>Nguồn: app/db/models.py:Category |
| user_id | INTEGER | INDEX, FK → user.id | — | Không | Ng??i s? h?u nh?m chi. <br>Nguồn: app/services/category_service.py:create_category |
| name | VARCHAR(120) | — | — | Không | T?n nh?m chi do ng??i d?ng cung c?p. <br>Nguồn: app/services/category_service.py:create_category |
| archived | BOOLEAN | — | False | Không | ??nh d?u nh?m chi ?? l?u tr?. <br>Nguồn: app/services/category_service.py:archive_category |

*Bảng Cập nhật trường trong Word. Tên*

## `budget_limit`

| Tên | Kiểu | Ràng buộc | Mặc định | NULL | Diễn giải |
| --- | --- | --- | --- | --- | --- |
| id | INTEGER | PK, CHECK ck_limit_scope_category | — | Không | ??nh danh phi?n b?n h?n m?c. <br>Nguồn: app/db/models.py:BudgetLimit |
| period_id | INTEGER | FK → budget_period.id | — | Không | K? ?p d?ng h?n m?c. <br>Nguồn: app/domain/rules.py:LimitVersion |
| category_id | INTEGER | FK → category.id, CHECK ck_limit_scope_category | — | Có | Nh?m chi ?p d?ng; NULL bi?u th? h?n m?c t?ng. <br>Nguồn: app/db/models.py:BudgetLimit |
| scope_key | INTEGER | CHECK ck_limit_scope_category, CHECK ck_limit_scope | 0 | Không | Kh?a ph?m vi h?n m?c; 0 l? t?ng, gi? tr? d??ng kh?p category_id. <br>Nguồn: app/db/models.py:ck_limit_scope_category |
| version | INTEGER | CHECK ck_limit_version | — | Không | S? phi?n b?n h?n m?c trong c?ng ph?m vi k?. <br>Nguồn: app/domain/rules.py:next_limit_version |
| amount_vnd | INTEGER | CHECK ck_limit_amount | — | Không | Gi? tr? h?n m?c d??ng, t?nh b?ng ??ng VND. <br>Nguồn: app/domain/rules.py:LimitVersion |
| effective_at | DATETIME | — | — | Không | Th?i ?i?m phi?n b?n h?n m?c b?t ??u c? hi?u l?c. <br>Nguồn: app/domain/rules.py:LimitVersion |
| note | VARCHAR(255) | — | — | Có | Ghi ch? t?y ch?n c?a phi?n b?n h?n m?c. <br>Nguồn: app/db/models.py:BudgetLimit |

*Bảng Cập nhật trường trong Word. Tên*

## `period_reconciliation`

| Tên | Kiểu | Ràng buộc | Mặc định | NULL | Diễn giải |
| --- | --- | --- | --- | --- | --- |
| id | INTEGER | PK | — | Không | ??nh danh k?t qu? ??i chi?u k?. <br>Nguồn: app/db/models.py:PeriodReconciliation |
| period_id | INTEGER | UNIQUE, FK → budget_period.id | — | Không | K? ?? ??ng ???c ??i chi?u. <br>Nguồn: app/services/close_service.py:close_period |
| total_vnd | INTEGER | CHECK ck_reconciliation_total | — | Không | T?ng giao d?ch th?c t? c?a k?, t?nh b?ng VND. <br>Nguồn: app/services/close_service.py:close_period |
| limit_close_vnd | INTEGER | CHECK ck_reconciliation_total | — | Không | H?n m?c t?i th?i ?i?m ??ng k?, VND. <br>Nguồn: app/services/close_service.py:close_period |
| limit_alert_vnd | INTEGER | CHECK ck_reconciliation_total | — | Có | H?n m?c t?i th?i ?i?m c?nh b?o n?u c?, VND. <br>Nguồn: app/services/close_service.py:close_period |
| exceed_close | BOOLEAN | — | — | Không | K?t qu? v??t theo h?n m?c l?c ??ng k?. <br>Nguồn: app/domain/reconciliation.py:reconcile_period |
| exceed_alert | BOOLEAN | — | — | Có | K?t qu? v??t theo h?n m?c l?c c?nh b?o n?u x?c ??nh ???c. <br>Nguồn: app/domain/reconciliation.py:reconcile_period |
| first_cross_day | INTEGER | — | — | Có | Ng?y ??u ti?n t?ng l?y k? v??t ng??ng theo ??i chi?u. <br>Nguồn: app/domain/reconciliation.py:first_cross_day |
| missed | BOOLEAN | — | — | Không | ??nh d?u tr??ng h?p b? s?t c?nh b?o theo quy t?c ??i chi?u. <br>Nguồn: app/domain/reconciliation.py:reconcile_period |
| lead_days | INTEGER | — | — | Không | S? ng?y b?o tr??c theo k?t qu? ??i chi?u. <br>Nguồn: app/domain/reconciliation.py:reconcile_period |
| details | JSON | — | <function dict at 0x0000020F86150540> | Không | Chi ti?t ??i chi?u d?ng JSON. <br>Nguồn: app/services/close_service.py:close_period |
| created_at | DATETIME | — | <function utc_now at 0x0000020F86150A40> | Không | Th?i ?i?m t?o ??i chi?u theo UTC. <br>Nguồn: app/db/models.py:utc_now |

*Bảng Cập nhật trường trong Word. Tên*

## `transaction`

| Tên | Kiểu | Ràng buộc | Mặc định | NULL | Diễn giải |
| --- | --- | --- | --- | --- | --- |
| id | INTEGER | PK | — | Không | ??nh danh giao d?ch g?c. <br>Nguồn: app/db/models.py:TransactionRecord |
| period_id | INTEGER | FK → budget_period.id | — | Không | K? ng?n s?ch ghi nh?n giao d?ch. <br>Nguồn: app/services/tx_service.py:create_transaction |
| category_id | INTEGER | FK → category.id | — | Có | Nh?m chi c?a giao d?ch n?u c?. <br>Nguồn: app/services/tx_service.py:create_transaction |
| txn_date | DATE | — | — | Không | Ng?y ph?t sinh giao d?ch. <br>Nguồn: app/domain/rules.py:LedgerVersion |
| entered_at | DATETIME | — | — | Không | Th?i ?i?m giao d?ch ???c nh?p; d?ng gi?i h?n d? li?u theo ng?y d? b?o. <br>Nguồn: app/domain/rules.py:as_of_entries |
| amount_vnd | INTEGER | CHECK ck_transaction_amount | — | Không | S? ti?n giao d?ch d??ng, t?nh b?ng VND. <br>Nguồn: app/domain/rules.py:positive_vnd |
| kind | VARCHAR(16) | CHECK ck_transaction_kind | expense | Không | Lo?i giao d?ch ???c ph?p: expense ho?c income. <br>Nguồn: app/domain/rules.py:validate_transaction |
| method | VARCHAR(80) | — | — | Không | Ph??ng th?c giao d?ch do ng??i d?ng ghi nh?n. <br>Nguồn: app/services/tx_service.py:create_transaction |
| review_status | VARCHAR(16) | — | none | Không | Tr?ng th?i r? so?t; m? s? d?ng none, pending, reviewed. <br>Nguồn: app/services/tx_service.py:create_transaction; mark_reviewed |

*Bảng Cập nhật trường trong Word. Tên*

## `forecast`

| Tên | Kiểu | Ràng buộc | Mặc định | NULL | Diễn giải |
| --- | --- | --- | --- | --- | --- |
| id | INTEGER | PK | — | Không | ??nh danh k?t qu? d? b?o. <br>Nguồn: app/db/models.py:Forecast |
| period_id | INTEGER | FK → budget_period.id | — | Không | K? ???c d? b?o. <br>Nguồn: app/services/forecast_service.py |
| budget_limit_id | INTEGER | FK → budget_limit.id | — | Không | Phi?n b?n h?n m?c g?n v?i k?t qu? d? b?o. <br>Nguồn: app/db/models.py:Forecast |
| mark_day | INTEGER | — | — | Không | Ng?y m?c c?a d? b?o trong k?. <br>Nguồn: app/config.py |
| data_as_of | DATE | — | — | Không | Ng?y gi?i h?n d? li?u ???c d?ng ?? d? b?o. <br>Nguồn: app/domain/forecasting.py:forecast_at |
| point_vnd | INTEGER | CHECK ck_forecast_point | — | Không | D? b?o ?i?m t?ng chi cu?i k?, t?nh b?ng VND. <br>Nguồn: app/domain/forecasting.py:ForecastResult |
| lo80_vnd | INTEGER | CHECK ck_forecast_interval | — | Không | C?n d??i kho?ng d? b?o danh ngh?a 80%, VND. <br>Nguồn: src/ngansach/models/probabilistic.py:fit_probabilistic |
| hi80_vnd | INTEGER | CHECK ck_forecast_interval | — | Không | C?n tr?n kho?ng d? b?o danh ngh?a 80%, VND. <br>Nguồn: src/ngansach/models/probabilistic.py:fit_probabilistic |
| lo90_vnd | INTEGER | CHECK ck_forecast_interval | — | Có | C?n d??i kho?ng d? b?o danh ngh?a 90%, VND khi c?. <br>Nguồn: src/ngansach/models/probabilistic.py:fit_probabilistic |
| hi90_vnd | INTEGER | CHECK ck_forecast_interval | — | Có | C?n tr?n kho?ng d? b?o danh ngh?a 90%, VND khi c?. <br>Nguồn: src/ngansach/models/probabilistic.py:fit_probabilistic |
| p_exceed | FLOAT | — | — | Có | X?c su?t d? b?o v??t h?n m?c n?u m? h?nh cung c?p. <br>Nguồn: app/services/forecast_service.py |
| method | VARCHAR(80) | — | — | Không | T?n ph??ng ph?p t?o d? b?o. <br>Nguồn: app/services/forecast_service.py |
| confidence | VARCHAR(32) | — | — | Không | Nh?n m?c tin c?y do ph??ng ph?p l?u l?i. <br>Nguồn: app/db/models.py:Forecast |
| details | JSON | — | <function dict at 0x0000020F860E4220> | Không | D? li?u gi?i th?ch/chi ti?t d? b?o d?ng JSON. <br>Nguồn: app/services/forecast_service.py |
| created_at | DATETIME | — | <function utc_now at 0x0000020F860E4540> | Không | Th?i ?i?m t?o d? b?o theo UTC. <br>Nguồn: app/db/models.py:utc_now |

*Bảng Cập nhật trường trong Word. Tên*

## `transaction_revision`

| Tên | Kiểu | Ràng buộc | Mặc định | NULL | Diễn giải |
| --- | --- | --- | --- | --- | --- |
| id | INTEGER | PK | — | Không | ??nh danh b?n ghi s?a ??i giao d?ch. <br>Nguồn: app/db/models.py:TransactionRevision |
| transaction_id | INTEGER | FK → transaction.id | — | Không | Giao d?ch g?c ???c s?a ??i. <br>Nguồn: app/domain/rules.py:next_transaction_revision |
| version | INTEGER | CHECK ck_revision_version | — | Không | S? phi?n b?n s?a ??i, b?t ??u sau phi?n b?n g?c. <br>Nguồn: app/domain/rules.py:next_transaction_revision |
| txn_date | DATE | — | — | Không | Ng?y ph?t sinh ???c l?u trong b?n s?a ??i. <br>Nguồn: app/domain/rules.py:LedgerVersion |
| entered_at | DATETIME | — | — | Không | Th?i ?i?m b?n s?a ??i ???c nh?p. <br>Nguồn: app/domain/rules.py:LedgerVersion |
| amount_vnd | INTEGER | CHECK ck_revision_amount | — | Không | S? ti?n d??ng c?a phi?n b?n giao d?ch, t?nh b?ng VND. <br>Nguồn: app/domain/rules.py:positive_vnd |
| kind | VARCHAR(16) | CHECK ck_revision_kind | expense | Không | Lo?i giao d?ch ???c ph?p: expense ho?c income. <br>Nguồn: app/domain/rules.py:validate_transaction |
| category_id | INTEGER | FK → category.id | — | Có | Nh?m chi c?a phi?n b?n giao d?ch n?u c?. <br>Nguồn: app/db/models.py:TransactionRevision |
| is_deleted | BOOLEAN | — | False | Không | ??nh d?u s? ki?n x?a m?m giao d?ch. <br>Nguồn: app/services/tx_service.py:revise_transaction |
| reason | VARCHAR(500) | — | — | Không | L? do ng??i d?ng cung c?p khi s?a/x?a giao d?ch. <br>Nguồn: app/domain/rules.py:validate_revision |

*Bảng Cập nhật trường trong Word. Tên*

## `alert`

| Tên | Kiểu | Ràng buộc | Mặc định | NULL | Diễn giải |
| --- | --- | --- | --- | --- | --- |
| id | INTEGER | PK | — | Không | ??nh danh c?nh b?o. <br>Nguồn: app/db/models.py:Alert |
| period_id | INTEGER | FK → budget_period.id | — | Không | K? ng?n s?ch c?a c?nh b?o. <br>Nguồn: app/services/alert_service.py:maybe_issue_alert |
| forecast_id | INTEGER | FK → forecast.id | — | Không | D? b?o l?m c?n c? c?nh b?o. <br>Nguồn: app/services/alert_service.py:maybe_issue_alert |
| budget_limit_id | INTEGER | FK → budget_limit.id | — | Không | Phi?n b?n h?n m?c ???c c?nh b?o tham chi?u. <br>Nguồn: app/services/alert_service.py:maybe_issue_alert |
| status | VARCHAR(16) | — | open | Không | Tr?ng th?i c?nh b?o; open, deferred ho?c resolved. <br>Nguồn: app/services/alert_service.py |
| issued_on | DATE | — | — | Không | Ng?y ph?t h?nh c?nh b?o. <br>Nguồn: app/services/alert_service.py:maybe_issue_alert |
| forecast_vnd | INTEGER | CHECK ck_alert_amount | — | Không | D? b?o ?i?m ???c ??ng b?ng trong c?nh b?o, VND. <br>Nguồn: app/services/alert_service.py:maybe_issue_alert |
| limit_vnd | INTEGER | CHECK ck_alert_amount | — | Không | H?n m?c ???c ??ng b?ng trong c?nh b?o, VND. <br>Nguồn: app/services/alert_service.py:maybe_issue_alert |
| p_exceed | FLOAT | — | — | Có | X?c su?t v??t ???c l?u c?ng c?nh b?o n?u c?. <br>Nguồn: app/services/alert_service.py:maybe_issue_alert |
| details | JSON | — | <function dict at 0x0000020F860E5D00> | Không | Gi?i th?ch v? d? li?u chi ti?t c?a c?nh b?o d?ng JSON. <br>Nguồn: app/services/alert_service.py:alert_content |

*Bảng Cập nhật trường trong Word. Tên*

## `decision`

| Tên | Kiểu | Ràng buộc | Mặc định | NULL | Diễn giải |
| --- | --- | --- | --- | --- | --- |
| id | INTEGER | PK | — | Không | ??nh danh quy?t ??nh c?a ng??i d?ng. <br>Nguồn: app/db/models.py:Decision |
| alert_id | INTEGER | INDEX, FK → alert.id | — | Không | C?nh b?o ???c ng??i d?ng x? l?. <br>Nguồn: app/services/alert_service.py:decide_alert |
| choice | VARCHAR(16) | — | — | Không | L?a ch?n ???c ph?p: confirm, reject ho?c defer. <br>Nguồn: app/domain/alerts.py:validate_decision |
| action | VARCHAR(32) | — | — | Không | H?nh ??ng ???c ph?p: postpone_spending, adjust_limit ho?c keep. <br>Nguồn: app/domain/alerts.py:validate_decision |
| reason | VARCHAR(500) | — | — | Có | L? do quy?t ??nh; b?t bu?c khi reject. <br>Nguồn: app/domain/alerts.py:validate_decision |
| new_limit_id | INTEGER | FK → budget_limit.id | — | Có | Phi?n b?n h?n m?c m?i n?u quy?t ??nh ?i?u ch?nh h?n m?c. <br>Nguồn: app/services/alert_service.py:decide_alert |
| created_at | DATETIME | — | <function utc_now at 0x0000020F8612F380> | Không | Th?i ?i?m ghi quy?t ??nh theo UTC. <br>Nguồn: app/db/models.py:utc_now |

*Bảng Cập nhật trường trong Word. Tên*

## Trigger chỉ-thêm-dòng

| Tên | Bảng | Thao tác bị chặn |
| --- | --- | --- |
| forbid_budget_limit_delete | budget_limit | DELETE |
| forbid_budget_limit_update | budget_limit | UPDATE |
| forbid_decision_delete | decision | DELETE |
| forbid_decision_update | decision | UPDATE |
| forbid_transaction_revision_delete | transaction_revision | DELETE |
| forbid_transaction_revision_update | transaction_revision | UPDATE |

*Bảng Cập nhật trường trong Word. Tên*

## test report

# Kết quả kiểm thử theo use case

Kết quả nhóm e2e: chưa chạy e2e: playwright._impl._errors.Error: Cannot launch Node.js executable at D:\Nam4\HK1\Quan_Tri_Tac_Nghiep_TMDT\Bao\New\.venv\Lib\site-packages\playwright\driver\node.exe: [WinError 5] Access is denied.

| Test case | Chức năng | Mô tả | Kết quả mong muốn | Kết quả thực tế | Trạng thái |
| --- | --- | --- | --- | --- | --- |
| UC01-TC01 | Đặt hạn mức | chính | Lưu phiên bản hạn mức mới | Đạt theo JUnit XML | Pass |
| UC01-TC02 | Cảnh báo hạn mức nhóm | phụ | Hiện nhắc và cho tiếp tục hoặc sửa | Đạt theo JUnit XML | Pass |
| UC01-TC03 | Sửa hạn mức | chính | Giữ phiên bản cũ và tạo phiên bản mới | Đạt theo JUnit XML | Pass |
| UC02-TC01 | Ghi giao dịch | chính | Ghi giao dịch và cập nhật chi lũy kế | Đạt theo JUnit XML | Pass |
| UC02-TC02 | Nghi trùng | phụ | Yêu cầu xác nhận trước khi ghi | Đạt theo JUnit XML | Pass |
| UC02-TC03 | Giao dịch vượt ngưỡng | phụ | Gắn trạng thái chờ rà soát | Đạt theo JUnit XML | Pass |
| UC03-TC01 | Sửa hoặc xóa giao dịch | chính | Tạo revision | Đạt theo JUnit XML | Pass |
| UC03-TC02 | Sửa sau đóng kỳ | ngoại lệ | Từ chối; yêu cầu có lý do được ghi revision | Đạt theo JUnit XML | Pass |
| UC04-TC01 | Tạo nhóm chi | chính | Tạo nhóm thuộc người dùng | Đạt theo JUnit XML | Pass |
| UC04-TC02 | Sửa/lưu trữ nhóm chi | phụ | Cập nhật trạng thái nhóm | Đạt theo JUnit XML | Pass |
| UC04-TC03 | Truy cập chéo nhóm | ngoại lệ | Trả 404 và không lộ dữ liệu | Đạt theo JUnit XML | Pass |
| UC05-TC01 | Xem tổng quan | chính | Hiện hạn mức và tổng chi | chưa chạy e2e: playwright._impl._errors.Error: Cannot launch Node.js executable at D:\Nam4\HK1\Quan_Tri_Tac_Nghiep_TMDT\Bao\New\.venv\Lib\site-packages\playwright\driver\node.exe: [WinError 5] Access is denied | Chưa chạy |
| UC05-TC02 | Xem tổng quan không có dữ liệu | ngoại lệ | Hiện trạng thái rỗng | chưa chạy e2e: playwright._impl._errors.Error: Cannot launch Node.js executable at D:\Nam4\HK1\Quan_Tri_Tac_Nghiep_TMDT\Bao\New\.venv\Lib\site-packages\playwright\driver\node.exe: [WinError 5] Access is denied | Chưa chạy |
| UC06-TC01 | Xem dự báo | chính | Hiện dự báo và khoảng | Đạt theo JUnit XML | Pass |
| UC06-TC02 | Ngăn rò rỉ dữ liệu tương lai | ngoại lệ | Không dùng giao dịch nhập muộn | Đạt theo JUnit XML | Pass |
| UC07-TC01 | Xem và xử lý cảnh báo | chính | Lưu quyết định và thời điểm | chưa chạy e2e: playwright._impl._errors.Error: Cannot launch Node.js executable at D:\Nam4\HK1\Quan_Tri_Tac_Nghiep_TMDT\Bao\New\.venv\Lib\site-packages\playwright\driver\node.exe: [WinError 5] Access is denied | Chưa chạy |
| UC07-TC02 | Bác bỏ cảnh báo | phụ | Lưu quyết định; thiếu lý do bị từ chối | Đạt theo JUnit XML | Pass |
| UC07-TC03 | Hoãn cảnh báo | phụ | Cảnh báo vẫn mở và không phát lại trùng | Đạt theo JUnit XML | Pass |
| UC08-TC01 | Rà soát giao dịch | chính | Đổi trạng thái sang reviewed | Đạt theo JUnit XML | Pass |
| UC08-TC02 | Đề xuất rà soát chưa đủ mẫu | ngoại lệ | Không đưa ra kết luận rà soát vượt ngưỡng | Đạt theo JUnit XML | Pass |
| UC09-TC01 | Đóng kỳ và đối chiếu | chính | Lưu tổng chi | Đạt theo JUnit XML | Pass |
| UC09-TC02 | Giao dịch nhập muộn trước khi đóng | phụ | Cho nhập trước khi đóng kỳ | chưa chạy e2e: playwright._impl._errors.Error: Cannot launch Node.js executable at D:\Nam4\HK1\Quan_Tri_Tac_Nghiep_TMDT\Bao\New\.venv\Lib\site-packages\playwright\driver\node.exe: [WinError 5] Access is denied | Chưa chạy |
| UC09-TC03 | Đóng kỳ chưa đủ điều kiện | ngoại lệ | Từ chối đóng kỳ | chưa chạy e2e: playwright._impl._errors.Error: Cannot launch Node.js executable at D:\Nam4\HK1\Quan_Tri_Tac_Nghiep_TMDT\Bao\New\.venv\Lib\site-packages\playwright\driver\node.exe: [WinError 5] Access is denied | Chưa chạy |
| UC10-TC01 | Xem lịch sử phiên bản và quyết định | chính | Hiện thứ tự thời gian và tham chiếu bản ghi | chưa chạy e2e: playwright._impl._errors.Error: Cannot launch Node.js executable at D:\Nam4\HK1\Quan_Tri_Tac_Nghiep_TMDT\Bao\New\.venv\Lib\site-packages\playwright\driver\node.exe: [WinError 5] Access is denied | Chưa chạy |
| UC10-TC02 | Xem lịch sử trống | ngoại lệ | Hiện danh sách rỗng | chưa chạy e2e: playwright._impl._errors.Error: Cannot launch Node.js executable at D:\Nam4\HK1\Quan_Tri_Tac_Nghiep_TMDT\Bao\New\.venv\Lib\site-packages\playwright\driver\node.exe: [WinError 5] Access is denied | Chưa chạy |

*Bảng Cập nhật trường trong Word. Test case*

## api

# API quản lý ngân sách

API dùng tiền **số nguyên đồng (₫)** và ngày ISO YYYY-MM-DD. Ở chế độ phát triển, /docs là mục lục endpoint tĩnh, /redoc chuyển tới đó và /openapi.json chứa đặc tả máy đọc được; chế độ production tắt cả ba đường dẫn. Route riêng tư cần Authorization: Bearer <access_token>; truy cập tài nguyên của người khác trả 404.

## Khởi động trên PowerShell

powershell

py -3.11 -m venv .venv

.\.venv\Scripts\Activate.ps1

python scripts/tasks.py setup

$env:BUDGET_DATABASE_URL = 'sqlite:///budget.db'

$env:JWT_SECRET = '<khoa-ngau-nhien-dai-cua-ban>'

python scripts/tasks.py run

Nếu không kích hoạt venv, dùng .\.venv\Scripts\python.exe thay python. make run gọi cùng lệnh trên máy có GNU Make. Ứng dụng đọc JWT_SECRET từ biến môi trường, hoặc từ .env ở gốc repo nếu biến môi trường chưa có; không commit .env. Các biến khác như APP_ENV, BUDGET_DATABASE_URL, CORS_ALLOWED_ORIGINS vẫn đặt trong môi trường. APP_ENV=production yêu cầu khóa JWT và tắt /docs, /redoc, /openapi.json. CORS mặc định chỉ dùng cùng origin; nếu cần frontend ở origin khác, đặt danh sách HTTP(S) tường minh trong CORS_ALLOWED_ORIGINS, phân tách bằng dấu phẩy. BUDGET_DATABASE_URL mặc định là sqlite:///budget.db; cần chạy migration trước khi dùng DB mới. Body HTTP quá 1 MiB trả 413; đăng nhập sai liên tiếp có thể trả 429.

## Endpoint

| Method | Đường dẫn | Tác dụng |
| --- | --- | --- |
| POST | /api/auth/register, /api/auth/login | Tạo tài khoản, đăng nhập; trả JWT có hạn |
| GET | /api/me | Xem tài khoản hiện tại |
| POST, GET | /api/periods | Tạo, liệt kê kỳ tháng |
| GET | /api/periods/{period_id}/overview | Lũy kế theo đồng hồ hiện tại |
| POST, GET | /api/periods/{period_id}/limits | Thêm phiên bản hạn mức, xem lịch sử |
| POST, GET | /api/categories | Tạo, liệt kê nhóm chi |
| PATCH, DELETE | /api/categories/{category_id} | Đổi tên, lưu trữ nhóm chi |
| POST, GET | /api/periods/{period_id}/transactions | Ghi, xem giao dịch |
| PATCH, DELETE | /api/transactions/{transaction_id} | Tạo revision sửa/xóa mềm; sau đóng kỳ cần lý do |
| GET | /api/periods/{period_id}/review | Gợi ý giao dịch cần rà soát |
| POST | /api/transactions/{transaction_id}/review | Đánh dấu đã rà soát |
| POST | /api/periods/{period_id}/forecasts/run | Dự báo tại mốc; cùng kỳ/mốc/phiên bản hạn mức thì trả snapshot cũ |
| GET | /api/periods/{period_id}/forecasts | Xem dự báo và limitations[] |
| GET | /api/alerts | Xem cảnh báo; có thể lọc ?period_id= |
| POST | /api/alerts/{alert_id}/decision | Xác nhận, bác bỏ hoặc hoãn; có thể chỉnh hạn mức |
| POST | /api/periods/{period_id}/close | Đóng kỳ sau ngày cuối tháng |
| GET | /api/periods/{period_id}/reconciliation, /api/periods/{period_id}/audit | Đối chiếu, truy vết |
| GET | /api/lab/results, /api/lab/model | Metadata và chỉ số chọn lọc đọc từ artifacts/results/ |
| POST | /api/demo/seed, /api/demo/advance, /api/demo/reset | Chỉ có khi DEMO_MODE=true; tạo dữ liệu thử, tiến đồng hồ, tạo lại bản demo cô lập |
| GET | /api/health | Kiểm tra tiến trình API và cờ demo_mode |

*Bảng Cập nhật trường trong Word. Method*

scripts/tasks.py run tự chạy alembic upgrade head cho DB đã cấu hình. /api/lab/results trả các chỉ số chọn lọc nguyên từ JSON nghiên cứu. /api/demo/reset cần token của tài khoản demo và trả token mới cùng seed_fingerprint; ID tài khoản đổi nhưng nội dung dữ liệu mô phỏng chuẩn hóa khớp byte với lần seed đầu (quyết định 019).

/api/auth/register, /api/auth/login, /api/lab/*, /api/health và /api/demo/seed là công khai. Những route còn lại yêu cầu token. demo/seed mặc định tạo tài khoản ngẫu nhiên và trả token; có thể nhận email, password của người gọi để sau đó thử /api/auth/login. Mật khẩu chỉ được lưu dưới dạng băm Argon2id và không có trong response.

## Ví dụ luồng chính

Các số tiền và ID dưới đây chỉ **minh họa cấu trúc API**, không phải kết quả nghiên cứu. Khi bật demo, có thể dùng DEMO_TODAY=2026-11-01 để thử tháng 30 ngày. Trên Windows, chạy python scripts/demo_flow.py để tự kiểm chứng toàn bộ luồng với Uvicorn và DB tạm.

http

POST /api/demo/seed

Content-Type: application/json

{"email":"demo@example.test","password":"mat-khau-thu-nghiem"}

Response 201 gồm user_id, period_id, history_months, simulated_today, access_token, token_type, seed và disclaimer. Dùng cùng email/mật khẩu với POST /api/auth/login để nhận token mới. Từ đây thêm Authorization: Bearer <token>.

Ví dụ trích đoạn response 201:

json

{"user_id":1,"period_id":7,"history_months":6,"simulated_today":"2026-11-01","access_token":"<JWT>","token_type":"bearer"}

http

POST /api/periods/7/transactions

Content-Type: application/json

Authorization: Bearer <token>

{"txn_date":"2026-11-01","amount_vnd":100000,"method":"cash"}

Response 201 trả id, period_id, txn_date, entered_at, amount_vnd, review_status, review_reasons. Nếu nghi trùng, API trả 409 needs_confirmation; gửi lại với "force":true để ghi. txn_date và ngày nhập đều phải không sau đồng hồ hiện tại; dự báo tại ngày d chỉ tính giao dịch có **cả hai ngày ≤ d**.

Ví dụ trích đoạn response 201:

json

{"id":12,"period_id":7,"txn_date":"2026-11-01","amount_vnd":100000,"review_status":"none","review_reasons":[]}

http

POST /api/demo/advance

Content-Type: application/json

Authorization: Bearer <token>

{"to_mark":true}

Response 200 gồm simulated_today và forecasts[]. Có thể gửi {"days":N} thay cho to_mark; mọi mốc 10/15/20/25 đi qua đều tự chạy dự báo. Dự báo có point_vnd, khoảng 80%/90%, p_exceed, method, data_as_of, contributions và limitations[]. p_exceed chỉ là ước lượng hiệu chuẩn trên dữ liệu mô phỏng; chính sách cảnh báo mặc định dùng theta.

Ví dụ trích đoạn response 200:

json

{"simulated_today":"2026-11-10","forecasts":[{"mark_day":10,"point_vnd":120000,"method":"lr","limitations":["Residuals from train-only model on validation; final model refit on train+validation, so formal split-conformal coverage is not guaranteed after refit."]}]}

http

POST /api/alerts/3/decision

Content-Type: application/json

Authorization: Bearer <token>

{"choice":"confirm","action":"adjust_limit","new_limit_vnd":200000}

Response 200 có new_limit_id và alert_status; điều chỉnh tạo phiên bản hạn mức mới. Bác bỏ ("choice":"reject") bắt buộc reason khác rỗng. Sau ngày cuối tháng, gọi POST /api/periods/7/close, rồi GET /api/periods/7/reconciliation và GET /api/periods/7/audit. Đối chiếu hiển thị cả hạn mức lúc cảnh báo và lúc đóng kỳ.

Ví dụ trích đoạn response 200:

json

{"alert_id":3,"choice":"confirm","action":"adjust_limit","new_limit_id":9,"alert_status":"resolved"}

## Mã lỗi

| HTTP | code thường gặp | Ý nghĩa |
| --- | --- | --- |
| 401 | authentication_required, invalid_token, invalid_credentials | Thiếu/sai/hết hạn token hoặc sai thông tin đăng nhập |
| 404 | not_found | Không tồn tại hoặc không thuộc người dùng hiện tại |
| 409 | needs_confirmation, conflict, period_closed, limit_required | Cần xác nhận nghi trùng hoặc trạng thái dữ liệu xung đột |
| 413 | body_too_large | Body vượt 1 MiB |
| 422 | invalid_input, invalid_mark, future_mark | Dữ liệu hoặc mốc không hợp lệ |
| 429 | login_rate_limited | Đăng nhập sai quá nhiều lần trong một phút; thử lại sau |

*Bảng Cập nhật trường trong Word. HTTP*

Lỗi trả JSON có code và message tiếng Việt; lỗi nội bộ không trả stack trace. Dữ liệu mô phỏng **chỉ áp dụng cho các kịch bản đã tạo**. API lab chỉ công bố metadata đã chọn; dữ liệu ngân hàng Berka là dòng tiền ra tài khoản, không phải chi tiêu hộ gia đình có phân loại.

# Tài liệu tham khảo

[ref01] Fowler, M. (2003). UML Distilled (3rd ed.). Addison-Wesley. — verified: false. Chưa kiểm tra lại thông tin ấn bản/trang từ nguồn thư viện.

[ref02] Larman, C. (2004). Applying UML and Patterns (3rd ed.). Prentice Hall. — verified: false. Chưa kiểm tra lại thông tin ấn bản/trang từ nguồn thư viện.

[ref03] Cockburn, A. (2001). Writing Effective Use Cases. Addison-Wesley. — verified: false. Chưa kiểm tra lại thông tin ấn bản/trang từ nguồn thư viện.

[ref04] Object Management Group. (2017). Unified Modeling Language, Version 2.5.1. — verified: false. Chưa kiểm tra trang/URL bản chuẩn trong lần chạy này.

[ref05] Object Management Group. (2011). Business Process Model and Notation, Version 2.0. — verified: false. Chưa kiểm tra trang/URL bản chuẩn trong lần chạy này.

[ref06] Hyndman, R. J., & Koehler, A. B. (2006). Another look at measures of forecast accuracy. International Journal of Forecasting. — verified: false. Chưa xác minh số trang/DOI.

[ref07] Brier, G. W. (1950). Verification of forecasts expressed in terms of probability. Monthly Weather Review. — verified: false. Chưa xác minh số trang/DOI.

[ref08] Breiman, L. (2001). Random Forests. Machine Learning. — verified: false. Chưa xác minh số trang/DOI.

[ref09] Chen, T., & Guestrin, C. (2016). XGBoost: A Scalable Tree Boosting System. KDD. — verified: false. Chưa xác minh số trang/DOI.

[ref10] Guo, C. et al. (2017). On Calibration of Modern Neural Networks. ICML. — verified: false. Chưa xác minh số trang/DOI.

[ref11] Vovk, V., Gammerman, A., & Shafer, G. (2005). Algorithmic Learning in a Random World. Springer. — verified: false. Chưa kiểm tra chi tiết ấn bản/trang.

[ref12] Angelopoulos, A. N., & Bates, S. (2021). A Gentle Introduction to Conformal Prediction. arXiv:2107.07511. — verified: false. Chưa xác minh phiên bản/bản ghi arXiv trong lần chạy này.

[ref13] Berka, P., & Šochorová, H. (1999). PKDD Discovery Challenge dataset documentation. — verified: false. Cần đối chiếu chính xác tên tài liệu và điều khoản nguồn dữ liệu.

[ref14] FastAPI, SQLAlchemy, SQLite, Alembic — tài liệu chính thức; phiên bản phần mềm ghi trong pyproject.toml. — verified: false. Cần điền đường dẫn và ngày truy cập sau khi xác minh.
