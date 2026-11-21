# P7 — Tài liệu, đồng bộ báo cáo/slide, chuẩn bị bảo vệ

**Mục tiêu:** xóa hết mâu thuẫn đã kiểm toán ở P0 bằng cách **sinh số liệu từ JSON**, chuẩn bị nội dung cập nhật báo cáo Word/slide và bộ câu hỏi phản biện. Tiền đề: P0–P6.

## Việc cần làm
1. **README.md** (tiếng Việt): mô tả, ảnh chụp màn hình, sơ đồ kiến trúc (Mermaid), cách chạy (`make setup/run/demo/exp-all/e2e`), cấu trúc repo, ánh xạ ERD, giới hạn.
2. **Số liệu sinh tự động** `scripts/build_report_inputs.py` (Jinja2 + JSON ⇒ `docs/generated/`): `tables_rq1.md`, `tables_rq2.md`, `tables_robustness.md`, `tables_external.md`, `figures/` (PNG), và `NUMBERS.json` (khóa → giá trị → nguồn JSON). Không số nào gõ tay.
3. **Nội dung cập nhật báo cáo** `docs/report_update/`: các mục tiếng Việt thay thế cho mục 2.4 (công cụ), 4.8 (nguyên mẫu & kiểm thử — nay là hệ thống FastAPI/SQLite + số test/coverage thật), 9.x (thực nghiệm: đối chứng, kịch bản S0–S3, xác suất vượt, hiệu chuẩn, Berka), mục 10 (giới hạn mới) và kết luận. Quy tắc viết: nêu cả kết quả bất lợi; "tốt hơn" chỉ khi khoảng tin cậy không chứa 0; dữ liệu mô phỏng luôn có câu giới hạn; Berka nêu đúng bản chất (dòng tiền ra tài khoản ngân hàng, ngân sách đại diện). Mỗi đoạn chứa số phải có chú thích khóa `NUMBERS.json`.
4. **Nội dung thay thế slide** `docs/report_update/slides.md`: viết lại **slide 8–9** theo số liệu mới (đang mâu thuẫn báo cáo), cập nhật slide 7 (hệ thống thật), thêm tối đa 2 slide: "Mô hình cho xác suất vượt + hiệu chuẩn" và "Kiểm chứng trên dữ liệu thật". Mỗi slide: tiêu đề kết luận, ≤ 4 gạch đầu dòng, nguồn số liệu.
5. **Cập nhật kiểm toán**: `docs/audit/INCONSISTENCIES.md` — mỗi mục đổi trạng thái *đã giải quyết bởi …* hoặc *còn tồn tại, lý do*. Không đóng mục nếu chưa có bằng chứng.
6. **Chuẩn bị bảo vệ** `docs/defense/`: `qa_phan_bien.md` (≥ 20 câu hỏi hội đồng có thể hỏi — vì sao dữ liệu mô phỏng, vì sao học máy không thắng, ý nghĩa ECE/xác suất vượt, vì sao Berka chỉ là kiểm chứng ngoại suy, chống rò rỉ BR06, vì sao bảng chỉ-thêm-dòng, BR18 chọn thế nào, điều gì chưa kiểm chứng… — mỗi câu có trả lời trung thực ngắn gọn kèm chỉ dẫn file/số liệu), `kich_ban_demo.md` (kịch bản 7 phút từng bước, câu thoại, dự phòng khi lỗi), `han_che_va_huong_phat_trien.md`.
7. `docs/decisions/` có chỉ mục `README.md`; `CHANGELOG.md`; `docs/traceability.md` cập nhật.

## Tiêu chí hoàn thành
- [ ] `python scripts/check_numbers.py` xanh (mọi số truy được về JSON).
- [ ] Không còn nhắc CatBoost ở tài liệu mới (trừ phần lịch sử thay đổi).
- [ ] Không câu nào khẳng định học máy vượt trội, hiệu quả trên hộ thực tế, hoặc cải thiện hành vi chi tiêu nếu không có bằng chứng tương ứng.
- [ ] `make all` tái tạo toàn bộ `docs/generated/` từ đầu.

## Không được làm
Không sửa trực tiếp file `.docx/.pptx` trong `legacy/`. Việc dựng lại Word/PowerPoint từ các nội dung trên làm ở bước riêng sau khi bạn rà soát.
