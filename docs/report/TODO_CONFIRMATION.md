# Danh sách cần xác minh và câu hỏi gộp

Trạng thái lấy từ repo ngày 2026-11-28. Nhóm A: tự kiểm chứng; B: người dùng cung cấp; C: quyết định nghiệp vụ; D: giảng viên; E: môi trường; F: ngoài phạm vi/chưa đủ điều kiện. `project_meta.yaml` có **8** trường TODO (không suy ra rằng chỉ có sáu ô trên bìa; cần xem PDF/Word để đếm ô hiển thị).

| ID/nhóm | Nội dung/vị trí | Vì sao chưa xong; bằng chứng | Mặc định đề xuất | Chủ thể | Câu hỏi cần xác nhận |
|---|---|---|---|---|---|
| T01/A | PDF đề tài cũ trong prompt | Đã có PDF gốc 20 trang; trích xuất văn bản nhận diện được hai AS-IS và 6/8 cải tiến, nhưng chưa render xem ảnh | Dùng trang PDF làm nguồn; rà trực quan khi renderer cho phép | Codex | Không cần hỏi lại về tệp PDF |
| T02/E | Render PDF hiện tại | Edge trong sandbox bị từ chối; ngoài sandbox ảnh chỉ có trang viewer trắng | Giữ trạng thái chưa rà trực quan | Môi trường/nhóm | CONFIRM-02: gửi bản ảnh từng trang hoặc chạy render bằng công cụ khác? |
| T03/B | 8 trường `project_meta.yaml` | institution, faculty, semester, group_name, supervisor, member.name, student_id, report_date đều TODO | Để trống/nhãn TODO; không điền giả | Nhóm | CONFIRM-03: cung cấp thông tin hành chính đã duyệt và số thành viên thực? |
| T04/B | Kế hoạch tuần | `ke_hoach_tuan.md` chỉ tổng hợp 2 tuần Git, cột phụ trách/mức hoàn thành/nhận xét TODO | Không đồng nhất commit với công sức cá nhân | Nhóm/GVHD | CONFIRM-04: số tuần thực tế, phân công, mức hoàn thành và nhận xét GVHD? |
| T05/C | BR08/09/11/13/16/18 | `docs/rules/BR.md`: ba mục Đề xuất, ba mục Cần chốt; config nguyên mẫu đã khóa | Giữ quy tắc đang dùng cho nguyên mẫu, ghi trạng thái học thuật | Nhóm/GVHD | CONFIRM-05: có phê duyệt chính thức các tham số/ngưỡng cho yêu cầu cuối không? |
| T06/C | Long Thành/BIDV | PDF gốc tr. 2 có Long Thành, tr. 4 có BIDV; nguồn bên ngoài PDF chưa được xác minh | Chỉ ghi là trường hợp tham chiếu trong báo cáo cũ, không gọi là khảo sát nhóm | Nhóm | CONFIRM-06: nhóm có nguồn tham khảo chính thức và muốn giữ hai trường hợp này không? |
| T07/đã chốt | Thu nhập, tiền khả dụng, báo cáo lịch sử phân bổ | Người dùng chọn CONFIRM-07=A | Chỉ mô tả là nhu cầu AS-IS hoặc hướng phát triển; không coi là chức năng hoàn thành | Nhóm | Không cần hỏi lại |
| T08/B | Khảo sát/phỏng vấn | Cả DOCX cũ và Mở đầu mới ghi AS-IS là giả thuyết | Không nêu có khảo sát | Nhóm | CONFIRM-08: có biên bản/phê duyệt khảo sát thực tế nào không? |
| T09/E | Playwright E2E | `test_summary.json`: e2e_ran=false, WinError 5 | Hiện trạng Chưa chạy; XML 18:32 chỉ là lịch sử | Môi trường | Chạy lại trên máy cho phép, lưu SHA/môi trường |
| T10/E | Docker, pip-audit, CI | Tài liệu bảo mật/chương 4–5 ghi chưa xác nhận ngoài runner | Không gọi là đã đạt | Môi trường | Cung cấp log chạy thật nếu có |
| T11/A | ERD và RTM | ERD 10 bảng đã sinh; RTM dùng XML E2E cũ dẫn đến Pass sai hiện trạng | Sửa provenance RTM ở giai đoạn triển khai | Codex | Không cần người dùng trả lời |
| T12/B | Nguồn Berka và 6 ref chưa verified | `references.yaml`; báo cáo chỉ xuất 8 nguồn verified | Không nâng trạng thái không có nguồn | Nhóm | CONFIRM-09: nhóm có bản gốc/URL chính thức của các nguồn còn thiếu? |
| T13/A | Kết quả thực nghiệm trong báo cáo | Bảng E4/JSON đã sinh; cần rà các nhận định cạnh CI | Không đổi số, seed, model active hoặc theta | Codex | Không cần người dùng trả lời |
| T14/đã chốt | Bố cục | Người dùng chọn CONFIRM-10=A; yêu cầu Word 15–25 trang, Times New Roman 13, giãn 1,3, căn đều | Giữ 5 chương; lồng cải tiến vào Ch.1–2; rút phụ lục trong Word | Nhóm | Word đã đo 25 trang; còn rà ảnh từng trang |
| T16/B | Sản phẩm thứ hai | Người dùng mới nêu sản phẩm thứ nhất là Word; chưa có nội dung sản phẩm thứ hai | Không tự suy đoán | Nhóm | CONFIRM-11: sản phẩm thứ hai là gì và nộp theo định dạng nào? |
| T15/F | KPI lợi ích, RACI vận hành | Chưa có triển khai/khảo sát người dùng thật | Ghi mục tiêu đo và phân công đề xuất | Nhóm | Chỉ chốt khi có kế hoạch thử nghiệm |

## Các lựa chọn cần xác nhận

**CONFIRM-01:** Đã giải quyết: PDF đề tài gốc được bổ sung trong `docs/report/`; không cần nhóm cung cấp lại. Còn cần ảnh render để xác minh bố cục và chữ trong hình.

**CONFIRM-07:** Đã chốt A: thu nhập/tiền khả dụng/báo cáo phân bổ chỉ là nhu cầu AS-IS và hướng phát triển.

**CONFIRM-10:** Đã chốt A: giữ 5 chương đúng mẫu, đặt phân tích cải tiến ở Ch.1–2; rút nội dung Word theo giới hạn 15–25 trang.

Các CONFIRM-02–06, 08–09 và 11 còn câu hỏi tại bảng; trả lời theo mã giúp cập nhật không nhầm nguồn.

Quét trạng thái bằng `rg` trên README, cấu hình, `app/`, `src/`, `docs/`, `scripts/` cho thấy 55 tệp có ít nhất một từ chỉ trạng thái chờ. Nhiều kết quả là nhãn trong audit/test hoặc docstring, không phải việc mới; bảng trên gom các nội dung cần hành động theo chủ thể. Không thay các nhãn “chưa chạy” thành Pass chỉ vì có XML lịch sử.
