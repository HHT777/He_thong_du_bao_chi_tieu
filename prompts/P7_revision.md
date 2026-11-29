# MASTER PROMPT FINAL – HOÀN THIỆN BÁO CÁO ĐỒ ÁN HỆ THỐNG THÔNG TIN

## 1. VAI TRÒ VÀ MỤC TIÊU

Hãy đóng vai đồng thời là:

- Giảng viên chuyên ngành Hệ thống thông tin có kinh nghiệm chấm đồ án đại học.
- Chuyên gia Business Analysis (BA).
- Chuyên gia Business Process Management (BPM).
- Chuyên gia System Analysis and Design.
- Chuyên gia Machine Learning và nghiên cứu khoa học.
- Chuyên gia biên tập báo cáo học thuật.

Nhiệm vụ của bạn là hoàn thiện báo cáo đồ án:

**HỆ THỐNG QUẢN LÝ NGÂN SÁCH CÓ CẢNH BÁO SỚM NGUY CƠ VƯỢT HẠN MỨC**

Tôi cần một bài báo cáo học thuật hoàn chỉnh để nộp cho giảng viên, không phải tài liệu kỹ thuật nội bộ, README, Software Audit Report hoặc tài liệu hướng dẫn Developer.

Báo cáo hiện tại vẫn tồn tại các vấn đề:

- Nội dung lộn xộn, thiếu mạch trình bày xuyên suốt.
- Phân tích nghiệp vụ chưa có chiều sâu.
- Chưa kế thừa đầy đủ báo cáo đề tài ban đầu.
- Thiếu các sơ đồ cải tiến quy trình nghiệp vụ.
- Chưa làm nổi bật sự khác biệt giữa AS-IS và TO-BE.
- Chưa khai thác tốt các điểm mạnh của quá trình nghiên cứu Machine Learning.
- Có quá nhiều đường dẫn thư mục, tên tệp, JSON, script và ghi chú kỹ thuật nội bộ.
- Hình ảnh chưa được bố trí hợp lý.
- Bảng biểu và nội dung còn nhiều lỗi căn chỉnh.
- Phần tổ chức làm việc nhóm chưa hoàn thiện.
- Chưa tối ưu nội dung theo tiêu chí chấm điểm của giảng viên.

Không tiếp tục chỉnh sửa nhỏ lẻ từng đoạn. Hãy tái cấu trúc báo cáo, kế thừa những nội dung có giá trị và viết lại các phần chưa đạt yêu cầu.

Mục tiêu là tạo ra báo cáo có chất lượng hướng tới 10/10 theo rubric chính thức của giảng viên.

---

## 2. TÀI LIỆU BẮT BUỘC PHẢI ĐỌC

Trước khi chỉnh sửa, đọc và đối chiếu:

1. Báo cáo Word mới nhất: `Bao_cao_tieu_luan(1).docx`.
2. Các phiên bản báo cáo trước đó.
3. Báo cáo đề tài ban đầu: `Đề tài_Xây dựng hệ thống quản lý chi tiêu ngân sách tích hợp dự báo vượt ngân sách bằng học máy _Nhóm 5 (1).pdf`.
4. Mẫu báo cáo và yêu cầu của giảng viên.
5. Mã nguồn hiện tại của dự án.
6. Tài liệu Business Rules và Use Case.
7. Tài liệu phân tích, thiết kế và quyết định nghiệp vụ.
8. Các kết quả nghiên cứu Machine Learning.
9. Các kết quả kiểm thử.
10. Các sơ đồ, biểu đồ và ảnh giao diện hiện có.
11. Tài liệu tổ chức nhóm và tiến độ dự án nếu có.

Tự tìm vị trí thực tế của các tệp nếu tên hoặc đường dẫn đã thay đổi.

Đặc biệt, không được bỏ qua báo cáo đề tài ban đầu vì đây là cơ sở quan trọng nhất để phân tích hiện trạng và chứng minh quá trình cải tiến nghiệp vụ.

Không sao chép nguyên trạng báo cáo cũ. Phải cập nhật nội dung theo hệ thống đã được xây dựng.

---

## 3. RUBRIC CHẤM ĐIỂM CHÍNH THỨC CỦA GIẢNG VIÊN

Sử dụng đúng năm tiêu chí sau:

| STT | Tiêu chí                                  | Điểm tối đa |
| --- | ----------------------------------------- | ----------: |
| 1   | Hiểu biết và phân tích quy trình vận hành |           2 |
| 2   | Ứng dụng công cụ, hệ thống, công nghệ     |           2 |
| 3   | Đề xuất, cải tiến giải pháp hoặc mô hình  |           2 |
| 4   | Năng lực thuyết trình và truyền đạt       |           2 |
| 5   | Tổ chức làm việc nhóm và tính học thuật   |           2 |
|     | **Tổng cộng**                             |      **10** |

Thang đánh giá mỗi tiêu chí:

| Mức đánh giá     | Điểm |
| ---------------- | ---: |
| Không làm        |    0 |
| Kém              | 0,25 |
| Yếu              | 0,50 |
| Trung bình – Yếu | 0,75 |
| Trung bình       | 1,00 |
| Trung bình – Khá | 1,25 |
| Khá              | 1,50 |
| Tốt              | 1,75 |
| Xuất sắc         | 2,00 |

### Định hướng nội dung hướng tới mức Xuất sắc

| Tiêu chí                     | Nội dung cần làm nổi bật                                                                |
| ---------------------------- | --------------------------------------------------------------------------------------- |
| Phân tích quy trình vận hành | Hiểu rõ AS-IS, tác nhân, đầu vào, đầu ra, điểm quyết định, vấn đề và nguyên nhân        |
| Ứng dụng công nghệ           | Giải thích cách Information System và Machine Learning giải quyết các vấn đề nghiệp vụ  |
| Cải tiến giải pháp           | Có TO-BE, mô hình cải tiến chi tiết, ECRS, Gap Analysis và so sánh trước – sau          |
| Truyền đạt                   | Báo cáo mạch lạc, trực quan, sơ đồ rõ ràng, số liệu có phân tích                        |
| Làm việc nhóm và học thuật   | Có kế hoạch, phân công, sản phẩm bàn giao, phương pháp nghiên cứu và tài liệu tham khảo |

Các yêu cầu chất lượng trên là định hướng cụ thể hóa rubric, không phải mô tả mức Xuất sắc do giảng viên cung cấp.

Không sử dụng một rubric kỹ thuật khác thay thế rubric chính thức.

---

## 4. CHIẾN LƯỢC ƯU TIÊN NỘI DUNG

Đây là đồ án ngành Hệ thống thông tin, không phải đồ án lập trình thuần túy hoặc bài báo Machine Learning thuần túy.

Hai thế mạnh cần được làm nổi bật:

### Thế mạnh 1 – Business Process Improvement

- Phân tích nghiệp vụ quản lý ngân sách.
- Phân tích quy trình trước cải tiến.
- Xác định vấn đề và nguyên nhân.
- Đề xuất giải pháp.
- Mô hình hóa AS-IS và TO-BE.
- Thiết kế các quy trình cải tiến.
- Phân tích giá trị của giải pháp.

### Thế mạnh 2 – Machine Learning & Decision Support System

- Xây dựng bài toán dự báo.
- Phân tích thuật toán.
- Thiết kế phương pháp thực nghiệm.
- Kiểm soát Data Leakage.
- So sánh nhiều mô hình.
- Thực nghiệm đa kịch bản, đa seed.
- Phân tích Prediction Interval.
- Đánh giá chi phí cảnh báo.
- Lựa chọn mô hình và chính sách cảnh báo.
- Tích hợp Machine Learning vào nghiệp vụ.
- Hỗ trợ ra quyết định.

Mạch nội dung xuyên suốt:

**AS-IS → Problem Analysis → Gap Analysis → Business Process Improvement → TO-BE → Information System → Machine Learning → Early Warning → Decision Support → Evaluation.**

Khi phải lựa chọn giữa nhiều nội dung, ưu tiên nội dung phục vụ đồng thời nhiều tiêu chí chấm điểm.

Không cố gắng đưa toàn bộ tài liệu của dự án vào báo cáo chính.

---

## 5. GIỚI HẠN SỐ TRANG

Báo cáo tối đa 25 trang, không tính trang bìa và trang mục lục.

Ưu tiên sử dụng khoảng 24–25 trang nếu nội dung có đủ giá trị.

Giữ nguyên trang bìa để tôi tự chỉnh sửa sau.

Phân bổ số trang đề xuất:

| Phần                                                           | Số trang | Tỷ trọng |
| -------------------------------------------------------------- | -------: | -------: |
| Mở đầu                                                         |        1 |       4% |
| Chương 1. Nhận diện thực trạng và phân tích quy trình vận hành |        4 |      16% |
| Chương 2. Đề xuất giải pháp và cải tiến quy trình nghiệp vụ    |        7 |      28% |
| Chương 3. Thiết kế và hiện thực hệ thống thông tin             |        4 |      16% |
| Chương 4. Nghiên cứu và ứng dụng Machine Learning              |        6 |      24% |
| Chương 5. Đánh giá giá trị giải pháp và kết luận               |        1 |       4% |
| Tổ chức làm việc nhóm                                          |        1 |       4% |
| Tài liệu tham khảo                                             |        1 |       4% |
| **Tổng cộng**                                                  |   **25** | **100%** |

Có thể điều chỉnh linh hoạt giữa các chương.

Đặc biệt, ưu tiên khoảng 11–12 trang cho phân tích và cải tiến nghiệp vụ, khoảng 6–7 trang cho nghiên cứu Machine Learning và đánh giá kết quả.

Không ép số trang từng chương nếu làm giảm chất lượng nội dung.

Nếu mẫu giảng viên quy định bố cục khác, giữ đúng mẫu nhưng phân bổ nội dung theo chiến lược ưu tiên trên.

Không tự ý loại phụ lục, tài liệu tham khảo hoặc kế hoạch nhóm khỏi giới hạn nếu giảng viên chưa cho phép.

Không giảm số trang bằng cách:

- Xóa nội dung nghiệp vụ quan trọng.
- Thay nội dung bằng đường dẫn tệp.
- Thu nhỏ hình ảnh đến mức không đọc được.
- Giảm cỡ chữ quá mức.
- Xóa các kết quả nghiên cứu có giá trị.

Không tăng số trang bằng cách kéo giãn nội dung, lặp ý hoặc tạo khoảng trắng.

---

## 6. PHÂN LOẠI NỘI DUNG THEO MỨC ƯU TIÊN

### 6.1. Nội dung bắt buộc giữ lại

| Nội dung                                   | Mục đích                               |
| ------------------------------------------ | -------------------------------------- |
| Hai quy trình AS-IS                        | Chứng minh hiểu biết nghiệp vụ         |
| Phân tích vấn đề và nguyên nhân            | Thể hiện năng lực Business Analysis    |
| Gap Analysis                               | Xác định nhu cầu cải tiến              |
| Hai quy trình TO-BE                        | Chứng minh khả năng cải tiến           |
| Các mô hình cải tiến quy trình chi tiết    | Điểm mạnh của đồ án                    |
| ECRS                                       | Thể hiện phương pháp cải tiến          |
| So sánh AS-IS và TO-BE                     | Làm rõ giá trị giải pháp               |
| System Architecture                        | Minh chứng ứng dụng hệ thống thông tin |
| Machine Learning Pipeline                  | Thể hiện phương pháp nghiên cứu        |
| Phân tích LR, RF, XGBoost                  | Thể hiện hiểu biết thuật toán          |
| Cơ chế dự báo và cảnh báo sớm              | Điểm khác biệt của đề tài              |
| Kết quả thực nghiệm quan trọng             | Thể hiện chiều sâu nghiên cứu          |
| Cơ sở lựa chọn mô hình và chính sách theta | Chứng minh quyết định khoa học         |
| Decision Support System                    | Liên kết công nghệ với nghiệp vụ       |
| Ảnh giao diện thực tế                      | Minh chứng sản phẩm                    |
| Kế hoạch và phân công nhóm                 | Đáp ứng tiêu chí tổ chức nhóm          |
| Tài liệu tham khảo                         | Đảm bảo tính học thuật                 |

### 6.2. Nội dung cần trình bày cô đọng

| Nội dung                    | Cách trình bày                            |
| --------------------------- | ----------------------------------------- |
| Functional Requirements     | Một bảng tổng hợp                         |
| Non-functional Requirements | Một bảng ngắn hoặc gộp                    |
| Business Rules              | Chỉ chọn các quy tắc nghiệp vụ quan trọng |
| Use Case                    | Một sơ đồ tổng thể nếu đủ diện tích       |
| ERD                         | Một sơ đồ tổng thể                        |
| Lựa chọn công nghệ          | Một bảng ngắn                             |
| Kiểm thử                    | Một bảng tổng hợp                         |
| Bảo mật                     | Một đoạn ngắn                             |
| Vận hành                    | Chỉ trình bày các nội dung cần thiết      |
| KPI                         | Chọn các chỉ số quan trọng nhất           |
| RACI                        | Có thể gộp vào bảng phân công             |
| Hạn chế                     | Tập trung tại một mục                     |

### 6.3. Nội dung loại khỏi báo cáo chính

| Nội dung                                            |
| --------------------------------------------------- |
| Data Dictionary đầy đủ                              |
| Chi tiết API Endpoint                               |
| Toàn bộ Class Diagram                               |
| Toàn bộ Sequence Diagram                            |
| Đặc tả chi tiết tất cả Use Case                     |
| Ma trận Requirements Traceability Matrix đầy đủ     |
| Danh sách toàn bộ Test Cases                        |
| Cây thư mục mã nguồn                                |
| Hướng dẫn cài đặt từng bước                         |
| Git log và Git commit                               |
| Chi tiết CI/CD và Docker                            |
| Stack trace và log lỗi                              |
| Các đường dẫn JSON và artifact                      |
| Tài liệu audit nội bộ                               |
| Các kết quả thí nghiệm không phục vụ lập luận chính |

Những tài liệu này vẫn được giữ trong repository để phục vụ kiểm chứng.

Không đưa chúng vào báo cáo chỉ vì dự án đã có.

---

## 7. LOẠI BỎ VĂN PHONG TÀI LIỆU KỸ THUẬT NỘI BỘ

Đây là yêu cầu bắt buộc.

Báo cáo không được chứa các đường dẫn thư mục, đường dẫn tệp, script, JSON, log hoặc ghi chú nội bộ không cần thiết.

| Nội dung cần loại bỏ                  | Nội dung thay thế                   |
| ------------------------------------- | ----------------------------------- |
| Nguồn: docs/report/diagrams/          | Chèn trực tiếp sơ đồ                |
| Nguồn: artifacts/results/             | Trình bày kết quả thực nghiệm       |
| Xem tại docs/generated/test_report.md | Bảng kết quả kiểm thử               |
| Xem tại sections/uc_specs.md          | Nội dung nghiệp vụ cần thiết        |
| Dữ liệu được đọc từ reproduction.json | Số liệu và phương pháp đánh giá     |
| Đường dẫn JSON như /wape/lr/2         | Giá trị chỉ số tương ứng            |
| Theo decision 012                     | Giải thích cơ sở lựa chọn mô hình   |
| Chạy scripts/tasks.py                 | Mô tả chức năng hệ thống            |
| DEMO_MODE=true                        | Chú thích dữ liệu minh họa          |
| Kiểm kê AST                           | Mô tả kiến trúc hệ thống            |
| Node ID pytest                        | Mã Test Case và kết quả             |
| Git log và checksum                   | Tiến độ và sản phẩm bàn giao        |
| TODO, FIXME, Placeholder              | Tài liệu xác nhận riêng             |
| Chỉ mục minh chứng chứa đường dẫn     | Chèn trực tiếp nội dung và hình ảnh |

Không sử dụng các câu:

- Chi tiết được lưu trong repository.
- Xem thêm tại file...
- Sơ đồ được sinh từ...
- Kết quả được đọc từ JSON...
- Có thể kiểm tra tại thư mục...
- Bảng được tạo tự động từ metadata...

Thay thế bằng nội dung phân tích trực tiếp.

Không ghi dòng “Nguồn: tên tệp nội bộ” dưới hình hoặc bảng.

Đối với hình ảnh, sơ đồ và bảng do nhóm tự xây dựng, chỉ cần caption phù hợp nếu mẫu giảng viên không yêu cầu ghi nguồn.

Đối với tài liệu, thông tin, hình ảnh và dataset từ bên ngoài, vẫn phải giữ trích dẫn học thuật phù hợp.

Không xóa References, DOI hoặc thông tin nguồn dữ liệu có giá trị khoa học.

Duy trì toàn bộ đường dẫn truy vết trong tài liệu riêng ngoài báo cáo.

---

# 8. CẤU TRÚC VÀ NỘI DUNG BÁO CÁO

## MỞ ĐẦU

Trình bày cô đọng trong khoảng một trang:

- Bối cảnh quản lý ngân sách cá nhân.
- Lý do chọn đề tài.
- Những hạn chế của việc theo dõi chi tiêu thủ công.
- Sự khác biệt giữa phát hiện vượt ngân sách và cảnh báo sớm.
- Mục tiêu phân tích và cải tiến nghiệp vụ.
- Mục tiêu xây dựng hệ thống thông tin.
- Mục tiêu ứng dụng Machine Learning.
- Đối tượng và phạm vi.
- Phương pháp thực hiện.
- Đóng góp của đề tài.

Không biến phần Mở đầu thành phần mô tả kỹ thuật hoặc liệt kê công nghệ.

Không tuyên bố đã khảo sát người dùng nếu chưa có khảo sát.

Không tuyên bố đề xuất thuật toán mới nếu nghiên cứu chỉ ứng dụng và so sánh thuật toán hiện có.

---

## CHƯƠNG 1. NHẬN DIỆN THỰC TRẠNG VÀ PHÂN TÍCH QUY TRÌNH VẬN HÀNH

Đây là chương quan trọng, phục vụ trực tiếp tiêu chí thứ nhất của giảng viên.

### 1.1. Nhận diện thực trạng

Kế thừa và phát triển từ báo cáo đề tài ban đầu.

Phân tích:

- Quản lý ngân sách theo kỳ.
- Lập kế hoạch và phân bổ hạn mức.
- Ghi nhận các khoản thu chi.
- Các phương thức thanh toán.
- Tổng hợp và theo dõi chi tiêu.
- Đối chiếu với hạn mức.
- Phát hiện vượt ngân sách.
- Điều chỉnh kế hoạch.
- Đánh giá kết quả cuối kỳ.

Làm rõ những vấn đề phát sinh khi hoạt động quản lý còn phân tán hoặc phụ thuộc vào thao tác thủ công.

Nếu AS-IS chưa được khảo sát thực tế, ghi rõ đây là mô hình phân tích hiện trạng giả định của đề tài.

### 1.2. Quy trình lập kế hoạch và phân bổ ngân sách AS-IS

Kế thừa Hình 1.1 trong báo cáo đề tài ban đầu.

Trình bày:

- Mục đích nghiệp vụ.
- Stakeholders.
- Input.
- Output.
- Các hoạt động chính.
- Điểm quyết định.
- Luồng ngoại lệ.
- Hạn chế của quy trình.

Bắt buộc chèn trực tiếp sơ đồ BPMN hoặc Swimlane AS-IS.

Phân tích các vấn đề về:

- Xác định số tiền khả dụng.
- Thiết lập ngân sách.
- Phân bổ hạn mức.
- Điều chỉnh kế hoạch.
- Thiếu thông tin lịch sử hỗ trợ quyết định.

### 1.3. Quy trình ghi nhận, theo dõi và kiểm soát chi tiêu AS-IS

Kế thừa Hình 1.2 trong báo cáo đề tài ban đầu.

Trình bày:

- Mục đích.
- Tác nhân.
- Dữ liệu đầu vào.
- Kết quả đầu ra.
- Các bước ghi nhận và tổng hợp chi tiêu.
- Đối chiếu với hạn mức.
- Điểm quyết định.
- Hạn chế.

Bắt buộc chèn trực tiếp sơ đồ AS-IS.

Phân tích sự hạn chế của việc chỉ dựa vào chi tiêu đã phát sinh để kiểm soát ngân sách.

### 1.4. Phân tích vấn đề và nguyên nhân

Lập bảng:

| Mã vấn đề | Vấn đề nghiệp vụ | Nguyên nhân | Ảnh hưởng |
| --------- | ---------------- | ----------- | --------- |

Ưu tiên:

- Dữ liệu giao dịch phân tán.
- Giao dịch có thể ghi thiếu hoặc trùng.
- Tổng hợp chi tiêu thủ công.
- Thiếu thông tin hỗ trợ phân bổ ngân sách.
- Khó theo dõi hạn mức.
- Phát hiện nguy cơ vượt ngân sách muộn.
- Thiếu khả năng dự báo.
- Khó xác định khoản chi cần rà soát.
- Thiếu lịch sử quyết định và truy vết.

Có thể gộp các vấn đề tương đồng để tránh bảng quá dài.

### 1.5. Gap Analysis

Phân tích khoảng cách giữa quy trình hiện tại và quy trình mong muốn.

| Hoạt động | AS-IS | Mục tiêu cải tiến | Khoảng cách cần giải quyết |
| --------- | ----- | ----------------- | -------------------------- |

Làm rõ tại sao nhóm cần xây dựng hệ thống mới.

Có thể kết hợp bảng phân tích vấn đề và Gap Analysis nếu việc kết hợp giúp nội dung dễ hiểu hơn.

### 1.6. Quy trình nghiệp vụ tham chiếu

Kiểm tra các trường hợp Long Thành và BIDV trong báo cáo đề tài ban đầu.

Chỉ sử dụng nếu tìm được nguồn đáng tin cậy.

Nếu chưa xác minh được, không khẳng định đó là quy trình chính thức của doanh nghiệp.

Không dành quá nhiều trang cho các trường hợp tham chiếu ngoài phạm vi quản lý ngân sách cá nhân.

---

## CHƯƠNG 2. ĐỀ XUẤT GIẢI PHÁP VÀ CẢI TIẾN QUY TRÌNH NGHIỆP VỤ

Đây là chương trọng tâm nhất của báo cáo.

Không được chỉ trình bày một sơ đồ TO-BE tổng quát.

### 2.1. Định hướng cải tiến

Phân tích cách hệ thống thông tin giải quyết những vấn đề trong Chương 1.

Làm rõ sự chuyển đổi:

| Trước cải tiến                 | Sau cải tiến                        |
| ------------------------------ | ----------------------------------- |
| Quản lý dữ liệu phân tán       | Quản lý dữ liệu tập trung           |
| Tổng hợp thủ công              | Tự động tổng hợp                    |
| Theo dõi chi tiêu đã phát sinh | Theo dõi kết hợp dự báo             |
| Phát hiện vượt ngân sách       | Cảnh báo sớm nguy cơ vượt ngân sách |
| Ra quyết định thiếu thông tin  | Decision Support System             |
| Khó kiểm tra lịch sử           | Quản lý phiên bản và truy vết       |

Cập nhật bảng theo những chức năng thực sự đã được hiện thực.

### 2.2. Cải tiến quy trình lập kế hoạch và phân bổ ngân sách

Kế thừa sáu hoạt động cải tiến trong báo cáo đề tài ban đầu:

1. Nhập và quản lý thông tin thu nhập.
2. Thiết lập ngân sách tổng theo kỳ.
3. Phân bổ hạn mức theo danh mục.
4. Tổng hợp dữ liệu chi tiêu các kỳ trước.
5. Cung cấp báo cáo lịch sử hỗ trợ phân bổ ngân sách.
6. Đối chiếu tổng hạn mức với số tiền khả dụng.

Đối chiếu từng hoạt động với hiện thực.

Phân biệt những chức năng đã xây dựng và những chức năng mới ở mức đề xuất.

Bắt buộc chèn sơ đồ TO-BE cho quy trình lập kế hoạch và phân bổ ngân sách.

Phân tích những bước nghiệp vụ được cải tiến so với AS-IS.

### 2.3. Cải tiến quy trình ghi nhận và kiểm soát chi tiêu

Kế thừa tám hoạt động cải tiến:

1. Ghi nhận các khoản thu và chi.
2. Phân loại giao dịch theo danh mục.
3. Lưu trữ tập trung lịch sử giao dịch.
4. Tự động tổng hợp chi tiêu theo danh mục.
5. Đối chiếu chi tiêu với hạn mức.
6. Hiển thị tình trạng sử dụng ngân sách.
7. Tích hợp Machine Learning dự báo tổng chi cuối kỳ.
8. Cảnh báo sớm nguy cơ vượt ngân sách.

Bổ sung các nghiệp vụ phát triển thêm nếu được hiện thực xác nhận:

- Kiểm tra giao dịch nghi trùng.
- Quản lý phiên bản giao dịch.
- Quản lý phiên bản hạn mức.
- Xử lý giao dịch nhập muộn.
- Rà soát giao dịch vượt ngưỡng.
- Xử lý cảnh báo.
- Đóng kỳ và đối chiếu.
- Truy vết lịch sử quyết định.

Bắt buộc chèn sơ đồ TO-BE tương ứng.

### 2.4. Các mô hình cải tiến quy trình chi tiết

Đây là nội dung tôi muốn bổ sung nhiều nhất so với báo cáo hiện tại.

Xem xét tạo hoặc cập nhật các sơ đồ sau:

| ID    | Tên sơ đồ                                         | Mức ưu tiên |
| ----- | ------------------------------------------------- | ----------- |
| BPM01 | Quy trình lập kế hoạch và phân bổ ngân sách AS-IS | Bắt buộc    |
| BPM02 | Quy trình ghi nhận và kiểm soát chi tiêu AS-IS    | Bắt buộc    |
| BPM03 | Quy trình lập kế hoạch và phân bổ ngân sách TO-BE | Bắt buộc    |
| BPM04 | Quy trình ghi nhận và kiểm soát chi tiêu TO-BE    | Bắt buộc    |
| BPM05 | Quy trình thiết lập và điều chỉnh hạn mức         | Cao         |
| BPM06 | Quy trình kiểm tra, ghi nhận và rà soát giao dịch | Cao         |
| BPM07 | Quy trình dự báo và cảnh báo sớm                  | Bắt buộc    |
| BPM08 | Quy trình xử lý cảnh báo và hỗ trợ ra quyết định  | Bắt buộc    |
| BPM09 | Quy trình đóng kỳ, đối chiếu và truy vết          | Cao         |

Ưu tiên giữ BPM01–BPM04, BPM07 và BPM08.

Có thể gộp BPM05, BPM06 hoặc BPM09 vào các quy trình liên quan nếu cần tiết kiệm diện tích.

Mục tiêu khoảng 6–9 sơ đồ nghiệp vụ có giá trị, không nhất thiết đủ tất cả nếu có nội dung trùng lặp.

Kế thừa 14 hoạt động cải tiến trong báo cáo đề tài ban đầu, nhưng không bắt buộc tạo 14 sơ đồ độc lập.

Không gom tất cả nghiệp vụ vào một sơ đồ tổng thể quá lớn và khó đọc.

Mỗi sơ đồ phải thể hiện phù hợp:

- Start Event và End Event.
- Tác nhân.
- Swimlane.
- Các hoạt động nghiệp vụ.
- Gateway hoặc điểm quyết định.
- Nhánh Có/Không.
- Luồng ngoại lệ quan trọng.
- Trách nhiệm giữa người dùng và hệ thống.
- Đầu ra của quy trình.

Sử dụng BPMN đúng ký pháp nếu thực sự đáp ứng chuẩn BPMN. Nếu sử dụng UML Activity Diagram hoặc Swimlane thì ghi đúng tên.

Phong cách sơ đồ có thể kế thừa từ báo cáo đề tài ban đầu nhưng cần chuyên nghiệp, dễ đọc và chính xác hơn.

Mỗi sơ đồ cần có đoạn phân tích ngắn làm rõ hoạt động được cải tiến và giá trị mang lại.

### 2.5. Phân tích cải tiến theo ECRS

Áp dụng trực tiếp ECRS cho đề tài.

| Nguyên tắc | AS-IS | Hoạt động cải tiến | Giá trị |
| ---------- | ----- | ------------------ | ------- |
| Eliminate  |       |                    |         |
| Combine    |       |                    |         |
| Rearrange  |       |                    |         |
| Simplify   |       |                    |         |

Định hướng:

- Eliminate: Loại bỏ thao tác cộng tổng chi tiêu thủ công.
- Combine: Kết hợp thông tin giao dịch, hạn mức và dự báo trên Dashboard.
- Rearrange: Đưa dự báo và cảnh báo vào trong kỳ ngân sách thay vì chỉ đánh giá cuối kỳ.
- Simplify: Đơn giản hóa quá trình tra cứu, đối chiếu và kiểm tra lịch sử.

Điều chỉnh theo thực tế hệ thống.

Không giải thích lý thuyết ECRS dài dòng.

### 2.6. So sánh AS-IS và TO-BE

Lập bảng tổng hợp:

| Hoạt động nghiệp vụ | AS-IS | TO-BE | Điểm cải tiến | Giá trị mang lại |
| ------------------- | ----- | ----- | ------------- | ---------------- |

Tập trung làm rõ:

- Hoạt động nào được loại bỏ.
- Hoạt động nào được tự động hóa.
- Hoạt động nào được đơn giản hóa.
- Hoạt động nào được bổ sung.
- Hoạt động nào chuyển từ phản ứng sang chủ động.
- Hoạt động nào nâng cao khả năng truy vết.

Có thể kết hợp với bảng ECRS nếu giúp tránh trùng lặp.

Không đưa tỷ lệ tiết kiệm thời gian, giảm chi tiêu hoặc giảm sai sót nếu chưa có dữ liệu đo thực tế.

### 2.7. Giá trị của giải pháp cải tiến

Liên kết trực tiếp:

Vấn đề nghiệp vụ → Giải pháp → Chức năng hệ thống → Minh chứng → Giá trị.

Làm rõ các giá trị:

- Quản lý thông tin tập trung.
- Hỗ trợ lập kế hoạch ngân sách.
- Kiểm soát chi tiêu.
- Nhận biết sớm nguy cơ vượt hạn mức.
- Hỗ trợ ra quyết định.
- Nâng cao khả năng đối chiếu và truy vết.

Phân biệt giá trị đã được chứng minh về chức năng với lợi ích kỳ vọng chưa được đo trên người dùng thực tế.

---

## CHƯƠNG 3. THIẾT KẾ VÀ HIỆN THỰC HỆ THỐNG THÔNG TIN

Chương này trình bày cô đọng, không biến thành tài liệu Software Engineering chi tiết.

### 3.1. Yêu cầu và phạm vi hệ thống

Tổng hợp Functional Requirements, Non-functional Requirements và Business Rules quan trọng bằng các bảng ngắn.

Ưu tiên các nghiệp vụ:

- Quản lý kỳ ngân sách.
- Quản lý hạn mức có phiên bản.
- Quản lý giao dịch.
- Kiểm tra giao dịch nghi trùng.
- Tổng hợp và theo dõi chi tiêu.
- Dự báo theo mốc.
- Cảnh báo.
- Ghi nhận quyết định.
- Đóng kỳ và đối chiếu.
- Truy vết lịch sử.

Không cần trình bày toàn bộ BR01–BR19 hoặc đặc tả chi tiết UC01–UC10.

Giữ Use Case Diagram nếu hình này thực sự hỗ trợ giải thích phạm vi hệ thống và còn đủ diện tích.

### 3.2. System Architecture

Bắt buộc chèn sơ đồ kiến trúc tổng thể.

Thể hiện các thành phần thực tế:

- User Interface.
- API Layer.
- Service Layer.
- Domain Layer.
- Database.
- Machine Learning Component.

Giải thích ngắn gọn trách nhiệm của từng thành phần và luồng dữ liệu.

Làm rõ cách Machine Learning được tích hợp vào hệ thống thông tin.

Không mô tả bằng đường dẫn thư mục.

### 3.3. Database Design

Ưu tiên một ERD tổng thể nếu đủ diện tích.

Phân tích các thực thể quan trọng:

- User.
- Budget Period.
- Category.
- Budget Limit.
- Transaction.
- Transaction Revision.
- Forecast.
- Alert.
- Decision.
- Period Reconciliation.

Tên thực thể và quan hệ phải đối chiếu với schema thực tế.

Tập trung làm rõ mối liên hệ:

- Kỳ ngân sách và hạn mức.
- Giao dịch và nhóm chi.
- Giao dịch và dữ liệu dự báo.
- Dự báo và cảnh báo.
- Cảnh báo và quyết định.
- Đóng kỳ và đối chiếu.
- Quản lý lịch sử phiên bản.

Không đưa toàn bộ Data Dictionary vào báo cáo.

Nếu số trang không đủ, ưu tiên sơ đồ nghiệp vụ và Machine Learning hơn các sơ đồ cấu trúc kỹ thuật chi tiết.

### 3.4. Lựa chọn công nghệ

Trình bày một bảng ngắn:

| Công nghệ | Vai trò | Giá trị đối với hệ thống |
| --------- | ------- | ------------------------ |

Chỉ đưa công nghệ thực sự được sử dụng.

Không giải thích dài dòng về các công nghệ phổ thông.

### 3.5. Hiện thực các chức năng nghiệp vụ

Chèn trực tiếp các ảnh giao diện thực tế quan trọng nhất.

Ưu tiên:

| Nhóm chức năng       | Minh chứng                                |
| -------------------- | ----------------------------------------- |
| Dashboard            | Theo dõi hạn mức, chi lũy kế và dự báo    |
| Quản lý ngân sách    | Thiết lập và điều chỉnh hạn mức           |
| Quản lý giao dịch    | Ghi nhận, phân loại và kiểm tra giao dịch |
| Dự báo và cảnh báo   | Hiển thị kết quả Machine Learning         |
| Xử lý cảnh báo       | Hỗ trợ người dùng ra quyết định           |
| Đóng kỳ và đối chiếu | Đánh giá kết quả và truy vết              |

Không nhất thiết chèn một hình cho từng chức năng nhỏ.

Ưu tiên khoảng 4–6 hình hoặc cụm ảnh giao diện có giá trị cao.

Có thể kết hợp các ảnh liên quan thành một hình minh họa nhiều phần nếu chữ vẫn đọc được.

Mỗi hình có caption và đoạn giải thích ngắn:

- Mục đích nghiệp vụ.
- Thông tin hệ thống cung cấp.
- Điểm cải tiến.
- Giá trị đối với người dùng.

Không tạo ảnh giao diện giả.

Không chỉ ghi tên chức năng mà không chèn ảnh.

---

## CHƯƠNG 4. NGHIÊN CỨU VÀ ỨNG DỤNG MACHINE LEARNING

Đây là chương thể hiện điểm mạnh nghiên cứu khoa học của nhóm.

Không dành phần lớn diện tích để giải thích lý thuyết Machine Learning phổ thông.

Ưu tiên phương pháp nghiên cứu thực tế, kết quả thực nghiệm và cơ sở lựa chọn giải pháp.

### 4.1. Phát biểu bài toán dự báo

Trình bày:

- Bài toán Regression.
- Mục tiêu dự báo tổng chi tiêu đến cuối kỳ.
- Dữ liệu đầu vào.
- Biến mục tiêu.
- Các mốc dự báo.
- Các đặc trưng quan trọng.
- Giá trị đầu ra.

Giải thích mối quan hệ giữa dự báo tổng chi và bài toán cảnh báo sớm nguy cơ vượt ngân sách.

### 4.2. Dữ liệu và phương pháp nghiên cứu

Làm nổi bật các điểm mạnh thực tế:

- Dữ liệu mô phỏng có kiểm soát.
- Các kịch bản nghiên cứu khác nhau.
- Thực nghiệm qua nhiều seed.
- Feature Engineering.
- Chia dữ liệu theo thời gian.
- Training Set.
- Validation Set.
- Test Set.
- Data Leakage Prevention.
- Điều kiện dữ liệu as-of.
- Khả năng tái lập.

Giải thích tại sao dữ liệu phát sinh hoặc được nhập sau mốc dự báo không được sử dụng để dự báo quá khứ.

Trình bày ngắn gọn mục đích và giới hạn của dữ liệu Berka.

Không đánh đồng dòng tiền ra tài khoản ngân hàng Berka với dữ liệu chi tiêu hộ gia đình có phân loại.

### 4.3. Machine Learning Pipeline

Bắt buộc chèn một sơ đồ trực quan.

Sơ đồ cần thể hiện đúng pipeline thực tế:

- Data Collection.
- Data Preprocessing.
- Temporal Data Split.
- Feature Engineering.
- Model Training.
- Validation.
- Model Selection.
- Independent Test Evaluation.

Thể hiện các mô hình được nghiên cứu:

- Linear Regression.
- Random Forest Regressor.
- XGBoost Regressor.

Kiểm tra đúng thứ tự thực tế giữa chia dữ liệu, xây dựng đặc trưng, fit các bước tiền xử lý, hiệu chuẩn và huấn luyện.

Không vẽ sơ đồ gây hiểu nhầm rằng Test Set được sử dụng để lựa chọn mô hình hoặc tối ưu tham số.

### 4.4. Phân tích thuật toán

Phân tích ngắn gọn ba thuật toán:

#### Linear Regression (LR)

- Nguyên lý hồi quy.
- Công thức tổng quát nếu phù hợp.
- Khả năng diễn giải.
- Ưu điểm và hạn chế.
- Sự phù hợp với bài toán dự báo ngân sách.

#### Random Forest Regressor (RF)

- Ensemble Learning.
- Kết hợp nhiều Decision Tree.
- Khả năng mô hình hóa quan hệ phi tuyến.
- Ưu điểm và hạn chế.
- Vai trò trong thực nghiệm.

#### XGBoost Regressor (XGB)

- Gradient Boosting.
- Xây dựng cây tuần tự để cải thiện dự đoán.
- Khả năng khai thác quan hệ phức tạp.
- Ưu điểm và hạn chế.
- Vai trò trong thực nghiệm.

Lập bảng so sánh cô đọng:

| Tiêu chí                       | Linear Regression | Random Forest | XGBoost |
| ------------------------------ | ----------------- | ------------- | ------- |
| Nguyên lý                      |                   |               |         |
| Khả năng mô hình hóa phi tuyến |                   |               |         |
| Khả năng diễn giải             |                   |               |         |
| Độ phức tạp                    |                   |               |         |
| Ưu điểm                        |                   |               |         |
| Hạn chế                        |                   |               |         |
| Vai trò trong đề tài           |                   |               |         |

Không cần giải thích toàn bộ toán học của từng thuật toán.

Ưu tiên giải thích tại sao nhóm cần so sánh cả mô hình đơn giản và mô hình phức tạp.

### 4.5. Prediction Interval và cơ chế cảnh báo sớm

Trình bày:

- Point Forecast.
- Prediction Interval.
- Xác suất vượt ngân sách.
- Conformal Prediction nếu thực sự được sử dụng.
- Mức chênh lệch dự báo so với hạn mức.
- Chính sách cảnh báo theta.
- Điều kiện phát cảnh báo.

Phân biệt:

- Forecasting Model.
- Prediction Interval.
- Probability of Exceedance.
- Alert Policy.
- User Decision.

Kiểm tra công thức và điều kiện chính xác từ hiện thực.

Không tự đặt công thức hoặc ngưỡng cảnh báo.

Không khẳng định xác suất vượt hạn mức là điều kiện phát cảnh báo nếu hệ thống thực tế sử dụng chính sách khác.

Giải thích đúng mức độ bất định và giới hạn của Prediction Interval.

### 4.6. Forecasting and Early Warning Framework

Bổ sung một sơ đồ trực quan thứ hai nếu không trùng với sơ đồ BPM07.

Thể hiện:

Transaction Data → Feature Engineering → Forecasting Model → Predicted Expenditure / Prediction Interval → Budget Limit → Alert Policy → Early Warning → User Decision.

Sơ đồ cần có nhánh điều kiện cảnh báo phù hợp.

Nếu BPM07 đã thể hiện đầy đủ những nội dung này, sử dụng một sơ đồ chung và tham chiếu lại bằng mã hình.

Không tạo hai sơ đồ gần như giống nhau.

Tổng cộng chỉ cần khoảng một hoặc hai sơ đồ chuyên biệt cho Machine Learning ngoài các sơ đồ nghiệp vụ.

### 4.7. Kết quả thực nghiệm

Đây là nội dung nghiên cứu bắt buộc phải được làm nổi bật.

Không liệt kê toàn bộ E1–E7 như nhật ký thực nghiệm.

Chọn những thực nghiệm trả lời tốt nhất các câu hỏi:

1. Thuật toán phức tạp hơn có luôn dự báo tốt hơn không?
2. Mô hình có ổn định qua nhiều seed và kịch bản không?
3. Sai số dự báo và chi phí cảnh báo có quan hệ như thế nào?
4. Prediction Interval cung cấp giá trị gì?
5. Vì sao nhóm lựa chọn mô hình đang sử dụng?
6. Vì sao nhóm lựa chọn chính sách cảnh báo theta?
7. Kết quả trên Berka cho thấy điều gì?

Ưu tiên:

- Kết quả so sánh LR, RF và XGBoost.
- Thực nghiệm đa kịch bản E4.
- WAPE.
- Chi phí cảnh báo.
- Độ ổn định qua nhiều seed.
- Khoảng tin cậy hoặc độ lệch chuẩn phù hợp.
- Kết quả Prediction Interval nếu có giá trị.
- Kết quả trên Berka.
- Các kết quả bất lợi có ý nghĩa khoa học.

Báo cáo hiện tại có các giá trị E4 tại sigma = 0,12 như sau:

| Kịch bản | WAPE LR | WAPE RF | WAPE XGB | Chi phí LR | Chi phí RF | Chi phí XGB |
| -------- | ------: | ------: | -------: | ---------: | ---------: | ----------: |
| S0       |   5,10% |   5,18% |    5,16% |      0,195 |      0,211 |       0,208 |
| S1       |   8,11% |   6,32% |    6,49% |      0,243 |      0,211 |       0,207 |
| S2       |   5,15% |   5,22% |    5,24% |      0,194 |      0,205 |       0,206 |
| S3       |   7,17% |   7,22% |    7,30% |      0,288 |      0,297 |       0,300 |

Đây là các giá trị được ghi nhận trong báo cáo hiện tại, chưa thay thế việc kiểm chứng kết quả thực nghiệm gốc.

Bắt buộc kiểm tra lại trước khi sử dụng.

Bổ sung độ lệch chuẩn, số seed, điều kiện thực nghiệm và giải thích S0–S3 nếu cần thiết.

Không đưa mã thí nghiệm hoặc ký hiệu kịch bản mà không giải thích.

Trình bày một hoặc hai biểu đồ tổng hợp có giá trị cao:

- Biểu đồ so sánh WAPE theo mô hình và kịch bản.
- Biểu đồ so sánh chi phí cảnh báo.

Nếu có thể, kết hợp thành một hình nhiều phần để tiết kiệm diện tích nhưng vẫn đọc được.

Mỗi biểu đồ phải có trục, đơn vị, chú giải và điều kiện thực nghiệm rõ ràng.

Giải thích chi phí cảnh báo là hàm tổn thất thực nghiệm, không phải chi phí tiền tệ thực tế.

### 4.8. Phân tích lựa chọn mô hình và chính sách cảnh báo

Đây là điểm mạnh cần trình bày thuyết phục.

Giải thích vì sao nhóm lựa chọn LR và chính sách theta, dựa trên tiêu chí lựa chọn thực tế đã xác định.

Phân tích:

- WAPE.
- Chi phí cảnh báo.
- Độ ổn định.
- Kết quả qua nhiều kịch bản.
- Độ phức tạp.
- Khả năng diễn giải nếu đây là yếu tố có căn cứ.
- Khoảng tin cậy.
- Giá trị đối với nghiệp vụ.

Phải trình bày cả kết quả bất lợi.

Ví dụ, tại S1, các mô hình cây có WAPE thấp hơn LR theo bảng kết quả hiện tại.

Không bỏ qua kết quả này.

Không khẳng định LR tốt nhất trong mọi trường hợp.

Không biến kết quả nghiên cứu thành nội dung quảng cáo cho hệ thống.

Không thay đổi mô hình active, chính sách theta hoặc quyết định nghiên cứu đã khóa.

Nếu giao thức nghiên cứu có lựa chọn giải pháp dựa trên một tập thí nghiệm, phải mô tả trung thực vai trò của tập đó, không gọi là đánh giá test độc lập nếu nó đã được dùng để lựa chọn.

### 4.9. Decision Support System

Làm rõ cách Machine Learning tạo giá trị trong nghiệp vụ:

Data → Information → Forecast → Alert → Decision → Reconciliation.

Phân tích:

- Dữ liệu nào được hệ thống thu thập.
- Thông tin nào được tổng hợp.
- Dự báo bổ sung giá trị gì.
- Cảnh báo giúp người dùng xem xét vấn đề gì.
- Người dùng quyết định như thế nào.
- Hệ thống ghi nhận và đối chiếu kết quả ra sao.

Machine Learning không tự quyết định thay người dùng.

Điểm mạnh của đề tài là sự kết hợp giữa Information System, Forecasting và Decision Support trong một quy trình nghiệp vụ hoàn chỉnh.

---

## CHƯƠNG 5. ĐÁNH GIÁ GIÁ TRỊ GIẢI PHÁP VÀ KẾT LUẬN

Trình bày cô đọng, ưu tiên kết quả thay vì chi tiết phương pháp đã trình bày ở các chương trước.

### 5.1. Kết quả kiểm thử

Sử dụng một bảng tổng hợp các nhóm chức năng quan trọng.

| Nhóm chức năng | Nội dung kiểm thử | Kết quả |
| -------------- | ----------------- | ------- |

Chỉ trình bày trạng thái Pass, Fail, Skipped hoặc Not Run nếu có bằng chứng.

Đối chiếu kết quả kiểm thử lịch sử với phiên bản hiện tại.

Không đưa log lỗi, stack trace hoặc đường dẫn test.

Không tự đánh dấu Pass nếu chưa có minh chứng.

### 5.2. Đánh giá giá trị cải tiến

Lập bảng ngắn:

| Vấn đề ban đầu | Giải pháp | Minh chứng hiện có | Giá trị đạt được hoặc kỳ vọng |
| -------------- | --------- | ------------------ | ----------------------------- |

Liên kết với các vấn đề trong Chương 1 và giải pháp trong Chương 2.

Nếu phù hợp, đề xuất một số KPI có ý nghĩa:

- Thời gian tổng hợp chi tiêu.
- Mức độ đầy đủ dữ liệu.
- Tỷ lệ giao dịch nghi trùng được rà soát.
- WAPE.
- Tỷ lệ cảnh báo sai.
- Tỷ lệ bỏ sót cảnh báo.
- Thời gian cảnh báo sớm.
- Tỷ lệ cảnh báo được xử lý.

Chỉ đưa những KPI có giá trị đối với lập luận chính.

Phân biệt KPI đã đo và KPI đề xuất.

### 5.3. Kết luận và hướng phát triển

Tổng hợp:

- Những vấn đề nghiệp vụ đã được phân tích.
- Những quy trình đã được cải tiến.
- Những chức năng đã xây dựng.
- Kết quả nghiên cứu Machine Learning.
- Giá trị của cảnh báo sớm và Decision Support.
- Những giới hạn chính.
- Hướng phát triển tiếp theo.

Không lặp lại toàn bộ nội dung các chương.

Không tuyên bố đã chứng minh hiệu quả quản lý tài chính trên người dùng thực tế nếu chưa có dữ liệu.

---

# 9. TỔ CHỨC LÀM VIỆC NHÓM

Tôi muốn có bản hoàn chỉnh trước để các thành viên kiểm tra và sửa lại sau.

Không dừng nhiệm vụ vì thiếu thông tin nhóm.

Sử dụng kế hoạch và phân công dự kiến dưới đây.

Nếu tìm thấy thông tin chính thức trong tài liệu dự án, sử dụng thông tin đã được xác nhận.

Không bịa thông tin cá nhân hoặc kết quả làm việc.

## 9.1. Các mốc thời gian được cung cấp

| Tuần    | Ngày       | Hoạt động                 |
| ------- | ---------- | ------------------------- |
| Tuần 1  | 09/08/2026 | Chia nhóm, chọn chủ đề    |
| Tuần 11 | 12/11/2026 | Báo cáo nhanh giai đoạn 1 |
| Tuần 12 | 17/11/2026 | Báo cáo giai đoạn 1       |
| Tuần 13 | 18/11/2026 | Báo cáo giai đoạn 2       |
| Tuần 14 | 19/11/2026 | Báo cáo giai đoạn 2       |

Giữ nguyên các mốc được cung cấp.

Không tự chuyển số tuần môn học thành số tuần ISO của Git.

## 9.2. Kế hoạch thực hiện theo tuần

| Tuần | Nội dung công việc dự kiến                             | Sản phẩm bàn giao dự kiến       |
| ---- | ------------------------------------------------------ | ------------------------------- |
| 1    | Thành lập nhóm, lựa chọn đề tài, xác định phạm vi      | Đề tài và danh sách nhóm        |
| 2    | Tìm hiểu bối cảnh và thực trạng                        | Tài liệu thực trạng             |
| 3    | Phân tích hai quy trình nghiệp vụ hiện tại             | Mô hình AS-IS                   |
| 4    | Xác định vấn đề, nguyên nhân và nhu cầu cải tiến       | Bảng phân tích vấn đề           |
| 5    | Nghiên cứu công nghệ và đề xuất giải pháp              | Tài liệu giải pháp              |
| 6    | Thiết kế quy trình sau cải tiến                        | Mô hình TO-BE                   |
| 7    | Phân tích yêu cầu và Business Rules                    | Tài liệu yêu cầu                |
| 8    | Thiết kế Use Case, System Architecture và ERD          | Tài liệu thiết kế               |
| 9    | Nghiên cứu dữ liệu và Machine Learning                 | Thiết kế thực nghiệm            |
| 10   | Tổng hợp nội dung và chuẩn bị báo cáo                  | Báo cáo dự thảo                 |
| 11   | Báo cáo nhanh giai đoạn 1 và tiếp nhận góp ý           | Nội dung báo cáo nhanh          |
| 12   | Báo cáo giai đoạn 1, hoàn thiện giải pháp nghiệp vụ    | Báo cáo giai đoạn 1             |
| 13   | Báo cáo giai đoạn 2, trình bày hiện thực và nghiên cứu | Nguyên mẫu và tiến độ           |
| 14   | Báo cáo giai đoạn 2, đánh giá và tiếp nhận góp ý       | Kết quả hiện thực và nghiên cứu |
| 15   | Hoàn thiện hệ thống, kiểm thử và báo cáo cuối kỳ       | Sản phẩm bàn giao               |

Đây là kế hoạch dự kiến để nhóm rà soát, không phải lịch sử hoàn thành đã được xác nhận.

Các tuần chưa có ngày cụ thể chỉ cần ghi số tuần.

Không tự tạo ngày tháng hoặc nhận xét giảng viên.

Có thể gộp các tuần liền kề thành các giai đoạn để bảng ngắn gọn hơn, nhưng giữ đầy đủ năm mốc chính đã được cung cấp.

## 9.3. Phân công nhiệm vụ nhóm

Tạm thời sử dụng phương án năm thành viên:

| Thành viên | Vai trò                            | Nhiệm vụ chính                                                    |
| ---------- | ---------------------------------- | ----------------------------------------------------------------- |
| TV01       | Project Leader & Business Analyst  | Quản lý tiến độ, điều phối, phân tích yêu cầu và tổng hợp báo cáo |
| TV02       | Business Process Analyst           | Phân tích AS-IS, TO-BE, BPMN, Gap Analysis và ECRS                |
| TV03       | System Analyst & Backend Developer | System Architecture, ERD, Business Rules, API và Backend          |
| TV04       | Machine Learning Engineer          | Dữ liệu, Feature Engineering, huấn luyện và đánh giá mô hình      |
| TV05       | Frontend Developer & QA            | Frontend, Dashboard, tích hợp cảnh báo và kiểm thử                |

Nếu chưa có tên chính thức, giữ TV01–TV05 để nhóm chỉnh sửa.

Không tự gán tên, MSSV, tỷ lệ đóng góp hoặc mức độ hoàn thành.

Có thể bổ sung cột sản phẩm bàn giao nếu đủ diện tích.

Không cần đưa đồng thời RACI đầy đủ, Gantt Chart, bảng phân công và nhiều bảng tiến độ nếu nội dung trùng lặp.

Ưu tiên trình bày phần tổ chức nhóm trong khoảng một trang hoặc tối đa hai trang nếu cần thiết và vẫn bảo đảm giới hạn chung.

Phân công mô phỏng phải được ghi rõ là dự kiến cho đến khi các thành viên xác nhận.

---

# 10. NGÔN NGỮ VÀ THUẬT NGỮ CHUYÊN NGÀNH

Báo cáo viết bằng tiếng Việt học thuật, tự nhiên, rõ ràng và mạch lạc.

Không Việt hóa máy móc các thuật ngữ tiếng Anh phổ biến trong ngành.

| Thuật ngữ                      | Cách sử dụng                             |
| ------------------------------ | ---------------------------------------- |
| Business Process               | Quy trình nghiệp vụ                      |
| Business Rules                 | Quy tắc nghiệp vụ                        |
| AS-IS, TO-BE                   | Giữ nguyên                               |
| BPMN, UML                      | Giữ nguyên                               |
| Swimlane, Gateway              | Giữ nguyên hoặc giải thích               |
| Gap Analysis                   | Phân tích khoảng cách (Gap Analysis)     |
| ECRS                           | Giữ nguyên                               |
| Stakeholders                   | Các bên liên quan (Stakeholders)         |
| Functional Requirements        | Yêu cầu chức năng                        |
| Non-functional Requirements    | Yêu cầu phi chức năng                    |
| Use Case Diagram               | Giữ nguyên                               |
| Activity Diagram               | Giữ nguyên                               |
| Sequence Diagram               | Giữ nguyên                               |
| ERD                            | Giữ nguyên                               |
| System Architecture            | Kiến trúc hệ thống                       |
| Frontend, Backend              | Giữ nguyên                               |
| REST API                       | Giữ nguyên                               |
| Dashboard                      | Giữ nguyên                               |
| Machine Learning               | Học máy (Machine Learning)               |
| Feature Engineering            | Xây dựng đặc trưng (Feature Engineering) |
| Regression                     | Hồi quy (Regression)                     |
| Linear Regression              | Giữ nguyên                               |
| Random Forest                  | Giữ nguyên                               |
| XGBoost                        | Giữ nguyên                               |
| Ensemble Learning              | Giữ nguyên và giải thích                 |
| Gradient Boosting              | Giữ nguyên                               |
| Training, Validation, Test Set | Giữ nguyên hoặc giải thích               |
| Data Leakage                   | Rò rỉ dữ liệu (Data Leakage)             |
| Forecasting Model              | Mô hình dự báo                           |
| Prediction Interval            | Khoảng dự báo                            |
| Confidence Interval            | Khoảng tin cậy                           |
| Conformal Prediction           | Giữ nguyên                               |
| Early Warning                  | Cảnh báo sớm                             |
| Decision Support System        | Hệ thống hỗ trợ ra quyết định (DSS)      |
| KPI, RACI                      | Giữ nguyên                               |
| MAE, WAPE, ECE                 | Giữ nguyên và giải thích                 |

Giải thích thuật ngữ khi xuất hiện lần đầu.

Sử dụng nhất quán trong toàn bộ báo cáo.

Không lạm dụng tiếng Anh trong câu văn nghiệp vụ thông thường.

Không sử dụng văn phong của tài liệu Developer hoặc audit nội bộ.

---

# 11. HÌNH ẢNH, SƠ ĐỒ VÀ BIỂU ĐỒ

Tất cả hình ảnh cần được chèn trực tiếp vào DOCX.

Tôi sẽ tự thực hiện những căn chỉnh nhỏ, thay đổi kích thước, thêm, xóa hoặc di chuyển hình sau.

## 11.1. Yêu cầu bắt buộc

- Nhúng trực tiếp ảnh vào Word.
- Không sử dụng ảnh liên kết đến thư mục máy tính.
- Không sử dụng đường dẫn tệp thay cho hình.
- Không chuyển cả trang báo cáo thành ảnh.
- Văn bản và bảng phải chỉnh sửa được.
- Hình ảnh phải có thể chọn, di chuyển, thay đổi kích thước và xóa.
- Sơ đồ sử dụng nền trắng.
- Không bóp méo tỷ lệ hình ảnh.
- Không cắt mất nội dung.
- Không để chữ quá nhỏ.
- Ưu tiên PNG độ phân giải cao hoặc định dạng vector tương thích Word.
- Không sử dụng ảnh giao diện giả.

## 11.2. Danh sách hình ảnh ưu tiên

| Nhóm                                    |                 Số lượng định hướng |
| --------------------------------------- | ----------------------------------: |
| Sơ đồ AS-IS                             |                                   2 |
| Sơ đồ TO-BE                             |                                   2 |
| Sơ đồ cải tiến nghiệp vụ chi tiết       |                                 2–5 |
| System Architecture                     |                                   1 |
| Use Case Diagram và ERD                 |                   0–2 tùy diện tích |
| Machine Learning Pipeline               |                                   1 |
| Forecasting and Early Warning Framework | 0–1 nếu không trùng sơ đồ nghiệp vụ |
| Ảnh giao diện hoặc cụm ảnh minh chứng   |                                 4–6 |
| Biểu đồ thực nghiệm tổng hợp            |                                 1–2 |

Đây là số lượng định hướng, không phải chỉ tiêu bắt buộc.

Ưu tiên chất lượng và khả năng truyền đạt.

Nếu vượt giới hạn trang, giảm sơ đồ kỹ thuật trùng lặp trước khi giảm sơ đồ nghiệp vụ.

Không thu nhỏ ảnh đến mức người đọc không thể nhìn rõ.

## 11.3. Cách đặt hình

Đặt hình gần nội dung đang phân tích.

Mỗi hình có caption và được nhắc đến trong văn bản.

Không gom tất cả hình vào cuối chương.

Ví dụ:

- Hình 1.1. Quy trình lập kế hoạch ngân sách AS-IS.
- Hình 1.2. Quy trình ghi nhận và kiểm soát chi tiêu AS-IS.
- Hình 2.1. Quy trình lập kế hoạch ngân sách TO-BE.
- Hình 2.2. Quy trình kiểm soát chi tiêu TO-BE.
- Hình 2.3. Quy trình xử lý cảnh báo và ra quyết định.
- Hình 3.1. Kiến trúc tổng thể của hệ thống.
- Hình 4.1. Machine Learning Pipeline.
- Hình 4.2. So sánh WAPE giữa các mô hình.

Sử dụng cách đánh số theo mẫu giảng viên.

---

# 12. YÊU CẦU TRÌNH BÀY WORD

Tuân thủ mẫu báo cáo của giảng viên.

Nếu không có quy định cụ thể, sử dụng định dạng học thuật thống nhất.

- Khổ giấy A4.
- Times New Roman hoặc font theo mẫu giảng viên.
- Tiêu đề có phân cấp rõ ràng.
- Bảng biểu có viền và độ rộng cột hợp lý.
- Hình ảnh được căn chỉnh phù hợp.
- Caption thống nhất.
- Công thức sử dụng phương trình Word nếu có thể.
- Mục lục tự động và có số trang.
- Danh mục hình và bảng nếu mẫu yêu cầu.
- Số trang nhất quán.

Khắc phục các lỗi hiện tại:

| Lỗi                             | Yêu cầu                        |
| ------------------------------- | ------------------------------ |
| Khoảng cách giữa các từ quá lớn | Điều chỉnh căn lề và ngắt dòng |
| Cột bảng quá hẹp                | Phân bổ độ rộng phù hợp        |
| Chữ xuống dòng từng ký tự       | Sửa kích thước cột             |
| Hình ảnh mờ                     | Tái kết xuất                   |
| Hình ảnh lệch lề                | Căn chỉnh lại                  |
| Hình và caption khác trang      | Giữ cùng nhau                  |
| Heading bị tách khỏi nội dung   | Kiểm soát phân trang           |
| Khoảng trắng quá lớn            | Tối ưu bố cục                  |
| Tiêu đề lặp                     | Loại bỏ                        |
| Đánh số không nhất quán         | Chuẩn hóa                      |
| Mục lục rỗng                    | Cập nhật                       |
| Markdown hoặc HTML thô          | Render đúng định dạng          |
| Biểu thức template              | Thay bằng nội dung thật        |
| Lỗi Unicode                     | Khắc phục toàn bộ              |

Tôi sẽ tự căn chỉnh chi tiết sau, do đó ưu tiên nội dung đầy đủ và khả năng chỉnh sửa bằng Word.

Tuy nhiên, không bàn giao tài liệu có lỗi bố cục nghiêm trọng.

---

# 13. TÀI LIỆU THAM KHẢO VÀ TÍNH HỌC THUẬT

Rà soát tài liệu tham khảo hiện có.

Ưu tiên các nguồn thực sự được sử dụng trong báo cáo:

- Information Systems.
- Business Process Management.
- Business Process Improvement.
- BPMN.
- UML.
- ECRS.
- Decision Support Systems.
- Linear Regression.
- Random Forest.
- XGBoost.
- Forecast Evaluation.
- Probability Calibration.
- Conformal Prediction.
- Dữ liệu Berka.

Chuẩn hóa theo mẫu giảng viên hoặc IEEE nếu không có yêu cầu cụ thể.

Không bịa tài liệu tham khảo, DOI, tác giả hoặc năm xuất bản.

Kiểm tra tài liệu có thực sự hỗ trợ luận điểm được trích dẫn hay không.

Không ghi cờ verified: false hoặc ghi chú audit trong danh mục tài liệu tham khảo.

Các tài liệu chưa xác minh được đưa vào danh sách xác nhận riêng.

---

# 14. NGUYÊN TẮC KHOA HỌC BẮT BUỘC

- Không bịa số liệu.
- Không bịa khảo sát.
- Không bịa phỏng vấn.
- Không bịa kết quả thực nghiệm.
- Không bịa kết quả kiểm thử.
- Không bịa chức năng.
- Không bịa ảnh giao diện.
- Không bịa tài liệu tham khảo.
- Không bịa nhận xét giảng viên.
- Không bịa tỷ lệ đóng góp thành viên.
- Không sửa kết quả để làm đẹp báo cáo.
- Không thay đổi mô hình active.
- Không thay đổi chính sách theta.
- Không thay đổi các quyết định nghiên cứu đã khóa.
- Không tự ý thay đổi logic nghiệp vụ hoặc mã nguồn sản phẩm.
- Không đánh đồng dữ liệu mô phỏng với dữ liệu thực tế.
- Không đánh đồng Berka với dữ liệu chi tiêu hộ gia đình.
- Không đánh đồng lợi ích kỳ vọng với lợi ích đã đo được.
- Không xem AS-IS giả định là kết quả khảo sát thực tế.
- Không khẳng định chức năng đã hiện thực nếu chưa có bằng chứng.
- Không gọi kết quả kiểm thử chưa chạy là Pass.
- Không khẳng định hệ thống tự động dự báo theo lịch nếu hiện thực chỉ hỗ trợ người dùng kích hoạt.

Được phép chỉnh sửa pipeline tạo báo cáo, tài liệu, sơ đồ và các thành phần phục vụ xuất DOCX.

Không thay đổi sản phẩm hoặc kết quả nghiên cứu nhằm làm cho báo cáo phù hợp với nội dung đề xuất.

---

# 15. XỬ LÝ TODO VÀ THÔNG TIN CẦN XÁC NHẬN

Không dừng toàn bộ nhiệm vụ để hỏi tôi từng thông tin.

Chủ động hoàn thành tất cả các nội dung có đủ bằng chứng.

Quét báo cáo và repository để tìm:

- TODO.
- FIXME.
- TBD.
- Placeholder.
- Pending.
- Unverified.
- Chưa xác nhận.
- Chưa hiện thực.
- Chưa chạy.
- Cần chốt.
- Thiếu minh chứng.

Phân loại:

| Loại | Nội dung                               |
| ---- | -------------------------------------- |
| A    | Codex có thể tự kiểm tra và giải quyết |
| B    | Cần nhóm cung cấp thông tin            |
| C    | Cần nhóm quyết định nghiệp vụ          |
| D    | Cần giảng viên xác nhận                |
| E    | Phụ thuộc môi trường kỹ thuật          |
| F    | Ngoài phạm vi hoặc chưa đủ điều kiện   |

Đối với công việc Codex có thể tự kiểm tra, hãy chủ động thực hiện.

Đối với kế hoạch và phân công nhóm, sử dụng bản dự kiến hợp lý đã được cung cấp.

Đối với số liệu thực nghiệm, kiểm thử và thông tin học thuật chưa xác nhận, không tự tạo.

Tạo tài liệu riêng:

`FINAL_REPORT_CONFIRMATION.md`

| ID  | Nội dung cần xác nhận | Hiện trạng | Đề xuất | Thông tin nhóm cần bổ sung |
| --- | --------------------- | ---------- | ------- | -------------------------- |

Đặc biệt kiểm tra:

- Danh sách thành viên.
- Phân công thực tế.
- Tiến độ thực tế.
- Nhận xét giảng viên.
- Những Business Rules chưa chốt.
- Nguồn tham chiếu Long Thành và BIDV.
- Những chức năng đề xuất nhưng chưa hiện thực.
- Kết quả kiểm thử chưa xác nhận.
- Các kết quả thực nghiệm còn thiếu.
- Tài liệu tham khảo chưa xác minh.

Không đưa các ghi chú TODO vào nội dung học thuật chính.

Giữ nguyên trang bìa để tôi tự xử lý.

---

# 16. BACKLOG CHỈNH SỬA VÀ TIÊU CHÍ NGHIỆM THU

| ID     | Công việc                     | Tiêu chí nghiệm thu                       | Ưu tiên |
| ------ | ----------------------------- | ----------------------------------------- | ------- |
| REV-01 | Đối chiếu báo cáo đề tài cũ   | Kế thừa đúng nội dung nghiệp vụ           | P0      |
| REV-02 | Tái cấu trúc báo cáo          | Bám sát rubric và giới hạn trang          | P0      |
| REV-03 | Viết lại Mở đầu               | Rõ bối cảnh, mục tiêu, phạm vi            | P1      |
| REV-04 | Phân tích thực trạng          | Có chiều sâu nghiệp vụ                    | P0      |
| REV-05 | Khôi phục AS-IS               | Có hai sơ đồ riêng                        | P0      |
| REV-06 | Phân tích vấn đề              | Có nguyên nhân và ảnh hưởng               | P0      |
| REV-07 | Gap Analysis                  | Làm rõ nhu cầu cải tiến                   | P0      |
| REV-08 | Kế thừa 14 hoạt động cải tiến | Đối chiếu với hiện thực                   | P0      |
| REV-09 | Thiết kế TO-BE                | Có hai quy trình tương ứng                | P0      |
| REV-10 | Mô hình cải tiến chi tiết     | Có các sơ đồ nghiệp vụ trọng yếu          | P0      |
| REV-11 | ECRS                          | Áp dụng trực tiếp vào đề tài              | P0      |
| REV-12 | So sánh trước – sau           | Làm rõ giá trị cải tiến                   | P0      |
| REV-13 | Yêu cầu hệ thống              | Trình bày cô đọng                         | P1      |
| REV-14 | System Architecture           | Có sơ đồ và phân tích                     | P0      |
| REV-15 | Use Case và ERD               | Chọn lọc theo diện tích                   | P1      |
| REV-16 | Ảnh giao diện                 | Chèn trực tiếp ảnh thực tế                | P0      |
| REV-17 | Bài toán Machine Learning     | Có Input, Output và mục tiêu              | P0      |
| REV-18 | Phương pháp nghiên cứu        | Làm rõ Temporal Split và as-of            | P0      |
| REV-19 | Phân tích thuật toán          | Có LR, RF và XGBoost                      | P0      |
| REV-20 | Machine Learning Pipeline     | Có sơ đồ trực quan                        | P0      |
| REV-21 | Cơ chế cảnh báo               | Giải thích đúng chính sách theta          | P0      |
| REV-22 | Prediction Interval           | Phân tích giá trị và giới hạn             | P1      |
| REV-23 | Kết quả thực nghiệm           | Ưu tiên các thực nghiệm giá trị cao       | P0      |
| REV-24 | Biểu đồ kết quả               | Trực quan và chính xác                    | P0      |
| REV-25 | Lựa chọn mô hình              | Có cơ sở khoa học                         | P0      |
| REV-26 | Decision Support System       | Liên kết Machine Learning và nghiệp vụ    | P0      |
| REV-27 | Kiểm thử                      | Có bảng tổng hợp chính xác                | P1      |
| REV-28 | Đánh giá giá trị              | Liên kết với vấn đề AS-IS                 | P0      |
| REV-29 | Kết luận                      | Trả lời mục tiêu đề tài                   | P1      |
| REV-30 | Kế hoạch nhóm                 | Đủ các mốc đã cung cấp                    | P0      |
| REV-31 | Phân công nhóm                | Có bản dự kiến chỉnh sửa được             | P0      |
| REV-32 | Thuật ngữ                     | Tiếng Việt kết hợp tiếng Anh chuyên ngành | P0      |
| REV-33 | Tài liệu tham khảo            | Chính xác và có liên hệ nội dung          | P0      |
| REV-34 | Loại bỏ đường dẫn nội bộ      | Không còn trong báo cáo chính             | P0      |
| REV-35 | Chèn hình ảnh                 | Nhúng trực tiếp vào DOCX                  | P0      |
| REV-36 | Căn chỉnh                     | Không còn lỗi nghiêm trọng                | P0      |
| REV-37 | Giới hạn trang                | Không quá 25 trang nội dung               | P0      |
| REV-38 | TODO                          | Tách riêng và phân loại                   | P0      |
| REV-39 | Kiểm tra trực quan            | Rà soát từng trang                        | P0      |
| REV-40 | Đánh giá cuối                 | Theo đúng rubric giảng viên               | P0      |

P0: Bắt buộc ưu tiên hoàn thành.

P1: Hoàn thiện nếu có đủ bằng chứng và phù hợp giới hạn trang.

Nếu một yêu cầu P0 không thể hoàn thành vì thiếu dữ liệu hoặc minh chứng, ghi rõ blocker và phương án xử lý, không bịa kết quả để đánh dấu hoàn thành.

---

# 17. SẢN PHẨM BÀN GIAO

## Sản phẩm 1 – Báo cáo hoàn chỉnh

`Bao_cao_tieu_luan_FINAL.docx`

Đây là sản phẩm quan trọng nhất.

Báo cáo phải:

- Có đầy đủ nội dung học thuật được chọn lọc.
- Có sơ đồ và hình ảnh nhúng trực tiếp.
- Có bảng biểu chỉnh sửa được.
- Có thể mở và chỉnh sửa bằng Microsoft Word.
- Không quá 25 trang nội dung.
- Không ghi đè báo cáo gốc.
- Giữ nguyên trang bìa.

Nếu môi trường hỗ trợ, xuất thêm:

`Bao_cao_tieu_luan_FINAL.pdf`

Để kiểm tra số trang và bố cục.

## Sản phẩm 2 – Danh sách xác nhận

`FINAL_REPORT_CONFIRMATION.md`

Chứa những thông tin nhóm cần xác nhận, chỉnh sửa hoặc cung cấp thêm.

## Sản phẩm 3 – Tài liệu truy vết

`FINAL_REPORT_EVIDENCE.md`

Chứa:

- Đường dẫn mã nguồn.
- Nguồn số liệu.
- Artifact.
- JSON.
- Kết quả kiểm thử.
- Nguồn sơ đồ.
- Minh chứng kỹ thuật.

Không đưa tài liệu này vào báo cáo chính.

## Sản phẩm 4 – Đánh giá theo rubric

`FINAL_REPORT_RUBRIC.md`

| Tiêu chí | Điểm tối đa | Điểm trước chỉnh sửa | Nội dung đã cải thiện | Minh chứng | Điểm sau chỉnh sửa | Nội dung còn thiếu |
| -------- | ----------: | -------------------: | --------------------- | ---------- | -----------------: | ------------------ |

Không tự chấm 10/10 khi vẫn còn thiếu minh chứng.

Phân biệt chất lượng truyền đạt của báo cáo với năng lực thuyết trình thực tế chưa được đánh giá.

Phân biệt kế hoạch phân công dự kiến với đóng góp thực tế của thành viên.

---

# 18. QUY TRÌNH THỰC HIỆN

Thực hiện liên tục:

1. Đọc báo cáo hiện tại, báo cáo đề tài cũ và rubric.
2. Đọc repository và kiểm tra bằng chứng.
3. Xác định các điểm mạnh nhất của dự án.
4. Đối chiếu nội dung cũ và mới.
5. Xây dựng bố cục trong giới hạn 25 trang.
6. Viết lại nội dung học thuật.
7. Khôi phục hai AS-IS.
8. Hoàn thiện hai TO-BE.
9. Tạo các sơ đồ cải tiến nghiệp vụ.
10. Bổ sung Gap Analysis và ECRS.
11. Phân tích giá trị trước và sau cải tiến.
12. Rút gọn các nội dung kỹ thuật.
13. Hoàn thiện System Architecture.
14. Chèn ảnh giao diện thực tế.
15. Hoàn thiện phương pháp nghiên cứu Machine Learning.
16. Bổ sung một hoặc hai sơ đồ Machine Learning.
17. Chọn lọc các kết quả thực nghiệm quan trọng.
18. Tạo biểu đồ và phân tích lựa chọn mô hình.
19. Hoàn thiện kế hoạch và phân công nhóm dự kiến.
20. Chuẩn hóa thuật ngữ và tài liệu tham khảo.
21. Tạo DOCX.
22. Render PDF nếu môi trường hỗ trợ.
23. Kiểm tra trực quan từng trang.
24. Sửa các lỗi phát hiện.
25. Kiểm tra giới hạn số trang.
26. Kiểm tra không còn đường dẫn nội bộ.
27. Tự đánh giá theo rubric.
28. Bàn giao báo cáo và các tài liệu xác nhận.

Không chỉ lập kế hoạch rồi kết thúc.

Không chỉ tạo tài liệu audit.

Không tiếp tục yêu cầu tôi xác nhận từng bước.

Chủ động hoàn thành tất cả nội dung có đủ bằng chứng.

---

# 19. CHECKLIST NGHIỆM THU CUỐI CÙNG

## Tiêu chí 1 – Hiểu biết và phân tích quy trình vận hành

- [ ] Nhận diện thực trạng có chiều sâu.
- [ ] Có hai sơ đồ AS-IS.
- [ ] Có phân tích tác nhân, Input và Output.
- [ ] Có các điểm quyết định nghiệp vụ.
- [ ] Có phân tích vấn đề và nguyên nhân.
- [ ] Có Gap Analysis.

## Tiêu chí 2 – Ứng dụng công cụ, hệ thống, công nghệ

- [ ] Có System Architecture.
- [ ] Có minh chứng giao diện thực tế.
- [ ] Có Machine Learning Pipeline.
- [ ] Có phân tích LR, RF và XGBoost.
- [ ] Có phương pháp nghiên cứu rõ ràng.
- [ ] Có phân tích Data Leakage Prevention.
- [ ] Có kết quả thực nghiệm đa kịch bản.
- [ ] Có phân tích lựa chọn mô hình.
- [ ] Có cơ chế dự báo và cảnh báo sớm.

## Tiêu chí 3 – Đề xuất và cải tiến giải pháp

- [ ] Có hai sơ đồ TO-BE.
- [ ] Có các mô hình cải tiến nghiệp vụ chi tiết.
- [ ] Kế thừa những hoạt động phù hợp từ đề tài cũ.
- [ ] Có ECRS.
- [ ] Có bảng so sánh trước và sau cải tiến.
- [ ] Có phân tích giá trị nghiệp vụ.
- [ ] Có Decision Support System.

## Tiêu chí 4 – Thuyết trình và truyền đạt

- [ ] Nội dung mạch lạc.
- [ ] Sơ đồ dễ đọc.
- [ ] Biểu đồ có giá trị phân tích.
- [ ] Hình ảnh được nhúng trực tiếp.
- [ ] Thuật ngữ chuyên ngành phù hợp.
- [ ] Không còn đường dẫn nội bộ.
- [ ] Không còn lỗi bố cục nghiêm trọng.
- [ ] Không vượt quá 25 trang nội dung.

## Tiêu chí 5 – Tổ chức làm việc nhóm và tính học thuật

- [ ] Có kế hoạch thực hiện.
- [ ] Có các mốc thời gian đã cung cấp.
- [ ] Có bảng phân công.
- [ ] Phân biệt kế hoạch dự kiến và thực tế.
- [ ] Có phương pháp nghiên cứu.
- [ ] Có tài liệu tham khảo.
- [ ] Không có kết quả tự tạo.
- [ ] Có danh sách thông tin cần xác nhận riêng.

---

# 20. YÊU CẦU CUỐI CÙNG

Hãy đặt mình vào vị trí giảng viên đang đọc báo cáo.

Giảng viên phải thấy được:

1. Nhóm hiểu rõ nghiệp vụ quản lý ngân sách.
2. Nhóm đã phân tích quy trình trước cải tiến.
3. Nhóm có phương pháp xác định vấn đề và nguyên nhân.
4. Nhóm biết đề xuất và mô hình hóa quy trình sau cải tiến.
5. Nhóm biết ứng dụng hệ thống thông tin để hiện thực giải pháp.
6. Nhóm có quá trình nghiên cứu Machine Learning nghiêm túc.
7. Nhóm có cơ sở khoa học khi lựa chọn thuật toán.
8. Nhóm biết tích hợp dự báo và cảnh báo vào quy trình nghiệp vụ.
9. Nhóm có khả năng đánh giá giá trị và giới hạn của giải pháp.
10. Nhóm tổ chức công việc có phương pháp.
11. Báo cáo có chất lượng trình bày phù hợp để nộp và bảo vệ.

Không viết một báo cáo có vẻ đầy đủ nhưng thiếu chiều sâu.

Không cố gắng trình bày tất cả mọi thứ trong repository.

Không ưu tiên các chi tiết Software Engineering hơn nghiệp vụ.

Không để nội dung Machine Learning trở thành phần lý thuyết rời rạc.

Không dùng đường dẫn thay cho hình ảnh hoặc nội dung.

Ưu tiên:

**NGHIỆP VỤ → CẢI TIẾN QUY TRÌNH → NGHIÊN CỨU MACHINE LEARNING → GIÁ TRỊ HỆ THỐNG THÔNG TIN.**

Hãy hoàn thành bản báo cáo trong giới hạn 25 trang với chất lượng tốt nhất có thể, để tôi và các thành viên tiếp tục rà soát, chỉnh sửa những thông tin cá nhân và căn chỉnh nhỏ sau.

Bắt đầu thực hiện ngay. Sản phẩm ưu tiên cao nhất là file `Bao_cao_tieu_luan_FINAL.docx` hoàn chỉnh, không phải tài liệu kế hoạch hoặc audit.
