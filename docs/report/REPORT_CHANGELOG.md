# Nhật ký chỉnh sửa báo cáo

## P7 revision — yêu cầu độ dài mới

Người dùng chốt CONFIRM-07=A và CONFIRM-10=A. Nguồn Word/Markdown giữ năm chương; phụ lục Word rút thành chỉ mục minh chứng. Các tài liệu UC, từ điển, RTM, test và API vẫn còn ở tệp nguồn riêng. Bản DOCX được Word mở chỉ đọc, phân trang lại và đo 25 trang; có 8 bảng, 7 hình. Phần thân, heading, caption và bảng dùng Times New Roman 13; Normal giãn 1,3 và căn đều. Chưa rà ảnh từng trang hoặc cập nhật PDF cũ.

| ID | Chương/mục | Vấn đề cũ | Nội dung đã sửa | Nguồn kiểm chứng | Trạng thái |
|---|---|---|---|---|---|
| FIX-01 | Chương 1 | Nội dung lặp | Tổ chức lại theo bài toán, hiện trạng, quy trình, bên liên quan và yêu cầu | `sections/chuong_1.md` | Đã sửa |
| FIX-02 | Chương 3 | Thiếu mục 3.4 | Bổ sung vận hành và trách nhiệm, chuẩn hóa số mục | `sections/chuong_3.md` | Đã sửa |
| FIX-03 | Toàn báo cáo | Văn phong giống tài liệu nội bộ | Viết lại Mở đầu/Chương 1/3, thêm giải thích trực tiếp | Section nguồn | Đã sửa một phần; các chương còn lại cần biên tập tiếp |
| FIX-04 | Toàn báo cáo | Chỉ dẫn đường dẫn mã thay cho nội dung | Bổ sung diễn giải nghiệp vụ và luồng dữ liệu trong các chương đã chỉnh | Section nguồn, BR/UC | Đã sửa một phần |
| FIX-05 | 5.2 | Token số liệu chưa render | Resolver Markdown/DOCX đọc `NUMBERS.json` qua alias có nguồn | `NUMBERS.json`, `number_aliases.yaml`, builder | Đã kiểm tra DOCX không còn token |
| FIX-06 | 5.2 | Thiếu tổng hợp định lượng | Sinh bảng E4 và biểu đồ WAPE từ kết quả JSON | `build_report_inputs.py`, artifacts | Đã sinh; số không thay đổi |
| FIX-07 | Phụ lục từ điển | Unicode lỗi | Lưu mô tả UTF-8 và dựng lại từ metadata | `column_descriptions.yaml`, SQLite | Đã đối chiếu |
| FIX-08 | DOCX | Markdown/HTML thô | Render bold, code, `<br>` và số alias ở builder | `build_report_docx.py` | Đã test alias; không thấy dấu Markdown thô trong DOCX trích xuất |
| FIX-09 | Bảng/hình | Caption chung chung | Caption lấy heading hoặc alt mô tả; hàng bảng không bị tách | `build_report_docx.py` | Đã sinh; chưa xem bố cục trang |
| FIX-10 | Use case | Bố cục dài, nguy cơ caption tách trang | Cập nhật PlantUML và PNG | `01_usecase.puml/png` | Đã render PNG; chưa rà trong Word |
| FIX-11 | Class/module | Sơ đồ dày, sát mép | Tách ORM, domain/schema, service và router | `10a`–`10e` PUML/PNG | Đã render; chưa rà trong Word |
| FIX-12 | Sơ đồ tuần tự | Chữ có thể nhỏ | Dùng PNG độ phân giải cao và phân nhóm hình | PlantUML, report builder | Chưa đo khả năng đọc trên trang Word |
| FIX-13 | DFD | Ranh giới ngữ cảnh chưa rõ | Tách sơ đồ ngữ cảnh khỏi DFD mức 1 | `13_dfd_muc0.puml`, `14_dfd_muc1.puml` | Đã render, trace test pass |
| FIX-14 | BPMN | Thiếu nhánh và trách nhiệm | Thêm swimlane, nhánh nghi trùng, cảnh báo, quyết định và đóng kỳ | `16_bpmn_to_be.puml` | Đã render; cần xem trang ngang/độ đọc |
| FIX-15 | Chương 4 | Thiếu hình giao diện | Chèn 5 ảnh Dashboard, giao dịch, cảnh báo, đối chiếu, Lab | `docs/screenshots/stage_c_*_1280.png` | Đã đưa vào nguồn dựng |
| FIX-16 | E2E | E2E thiếu do môi trường | Probe Chromium thật, báo lý do trong test report | `test_summary.json` | Chưa chạy: Playwright nhận WinError 5 |
| FIX-17 | Báo cáo test | Đường dẫn máy cá nhân và log dài | Che đường dẫn trong lý do probe, chỉ tóm lược trạng thái | `build_test_report.py`, test report | Đã kiểm tra nội dung sinh |
| FIX-18 | Tài liệu tham khảo | Có nguồn chưa xác minh | Chỉ xuất 8 nguồn verified; giữ 6 nguồn còn lại ở trạng thái chờ | `references.yaml` | Chưa hoàn tất toàn bộ |
| FIX-19 | Mục lục/danh mục | Trường Word chưa được kiểm tra | Builder tạo trường động và caption đánh số | `build_report_docx.py` | Chưa xác minh cập nhật trường trong Microsoft Word |
| FIX-20 | Chương 5/Kết luận | Discussion/limitations lặp | Gộp phần Berka vào thảo luận, rút gọn kết luận lặp | `chuong_5.md`, `ket_luan.md` | Đã sửa |
| FIX-21 | Truy vết | Thiếu liên kết yêu cầu–test | Sinh ma trận UC/BR từ rules, tests và JUnit XML | `requirements_traceability.md` | Đã sinh; cần xem lại nội dung trước nộp |
| FIX-22 | Giá trị nghiệp vụ | Thiếu tiêu chí và giới hạn | Phân biệt giá trị nguyên mẫu với lợi ích chưa đo, nêu KPI cần đánh giá | `chuong_5.md` | Đã sửa, không tuyên bố tác động thực địa |
| FIX-23 | Kế hoạch tuần | Sao chép Git log | Nhóm commit theo tuần/chủ đề, không suy diễn đóng góp cá nhân | `build_weekly_plan.py`, `ke_hoach_tuan.md` | Đã sinh; thông tin thành viên còn TODO |
| FIX-24 | Từ điển | Callable có địa chỉ bộ nhớ | Chuẩn hóa callable thành tên ổn định như `utc_now()` | `build_schema_reference.py` | Đã sửa |

## Nguồn dựng

PowerShell: `.\.venv\Scripts\python.exe scripts/tasks.py report` chạy pipeline sinh số, sơ đồ, báo cáo test, ma trận truy vết, Markdown, DOCX và kiểm tra số. E2E phụ thuộc khả năng khởi chạy Chromium.
