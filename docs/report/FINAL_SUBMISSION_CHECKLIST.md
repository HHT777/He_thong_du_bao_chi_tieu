# Checklist trước khi nộp

## Hoàn thành và đã kiểm chứng

- [x] Số trong bảng kết quả có nguồn `NUMBERS.json` và artifacts JSON.
- [x] DOCX và Markdown được dựng lại từ section nguồn trong repository.
- [x] Từ điển dữ liệu đối chiếu: 10 bảng, 86 cột, 6 trigger; không thiếu diễn giải.
- [x] Kiểm thử nhanh ghi từ JUnit XML: 134 passed, 0 failed, 29 deselected.
- [x] DOCX trích xuất không còn biểu thức số `{{ n(...) }}`; kiểm tra được tiếng Việt UTF-8.
- [x] Chỉ 8 tài liệu tham khảo verified được đưa vào danh mục báo cáo.
- [x] Dữ liệu, seed, tham số mô hình và `legacy/` không được chỉnh trong lần rà soát này.
- [x] Word mở DOCX ở chế độ chỉ đọc, phân trang lại và đo 25 trang; Normal, heading, caption và ô bảng dùng Times New Roman 13, giãn dòng Normal 1,3, căn đều. Sau khi điền metadata, phải đo lại vì hiện đang ở đúng giới hạn trên.

## Hoàn thành nhưng chưa kiểm chứng

- [ ] Bố cục từng trang DOCX, mục lục/danh mục hình-bảng và caption cùng trang: đã đo số trang bằng Word, chưa xem ảnh render từng trang.
- [ ] Độ đọc thực tế của các sơ đồ sau khi đặt vào trang Word: PNG đã render, nhưng chưa rà mắt trên tài liệu phân trang.
- [ ] E2E: probe Chromium bị `WinError 5`; cần chạy lại ở Windows nơi Playwright khởi chạy được browser.

## Chưa hoàn thành

- [ ] Xác minh bibliographic metadata của 6 nguồn đang `verified: false`.
- [ ] Thực hiện các cổng vận hành ngoài máy phát triển (Docker, pip-audit nếu có mạng, CI ngoài runner, nhiều worker).
- [ ] Chạy lại e2e và cập nhật test report, rồi tái tạo DOCX/Markdown.

## Cần thành viên nhóm cung cấp thông tin

- [ ] Điền 8 trường hành chính TODO: tên thành viên, mã sinh viên, lớp, giảng viên hướng dẫn và thông tin bìa theo biểu mẫu.
- [ ] Xác nhận số liệu/nhận xét thành viên và ý kiến GVHD; không suy ra từ Git log.
- [ ] Nhóm đọc soát nội dung, trích dẫn, tên sơ đồ và xác nhận bản cuối trước khi nộp.

## Tạo bản cuối

Sau khi các mục trên được giải quyết: chạy `.\.venv\Scripts\python.exe scripts/tasks.py report`, mở DOCX trong Word, cập nhật trường, rà từng trang và xuất PDF nếu được yêu cầu. Chưa đánh dấu bản hiện tại là bản cuối.
