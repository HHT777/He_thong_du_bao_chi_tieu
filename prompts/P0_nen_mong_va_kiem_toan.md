# P0 — Dọn nền móng: cấu trúc repo, bảo toàn tài liệu gốc, kiểm toán mâu thuẫn

**Mục tiêu:** biến thư mục đồ án rời rạc thành một repo có cấu trúc, chạy được `make check`, và lập danh sách **mọi mâu thuẫn số liệu/kết luận** giữa báo cáo, slide, notebook, mã. Phiên này **không đổi bất kỳ con số nào**.

## Bối cảnh
Thư mục hiện tại chứa file gốc của đồ án: `Bao_cao_do_an.docx`, `Bao_cao_tong_the_quan_ly_ngan_sach.docx`, `Slide_do_an.pptx`, `thuc_nghiem_du_bao_ngan_sach.ipynb` (bản mới nhất, dùng XGBoost), `thuc_nghiem.py` (bản cũ, dùng GradientBoosting), `ket_qua.json` + `ket_qua_do_nhay.json` + `du_lieu_mo_phong.csv` (sinh từ bản cũ), `du_lieu_mo_phong_tieng_viet.csv` (sinh từ notebook mới), `kiem_thu_nguyen_mau.js`, và một file HTML nguyên mẫu mà tên bị lỗi mã hóa kiểu `Nguy#U00ean m#U1eabu ....html`. Hãy đọc `AGENTS.md` trước.

## Việc cần làm
1. **Cấu trúc**
   ```
   legacy/            # file gốc, chỉ đọc (git mv), kèm CHECKSUMS.sha256 và legacy/README.md giải thích từng file
   src/ngansach/      # lõi khoa học (P1+)
   experiments/       # script chạy thực nghiệm (P1+)
   app/               # FastAPI (P4)
   web/               # frontend (P5)
   tests/  docs/{rules,audit,decisions,generated}  artifacts/{results,models,figures}  data/{external,processed}
   .github/workflows/
   ```
   Đổi tên file HTML lỗi mã hóa thành `legacy/nguyen-mau-ngan-sach.html` (đúng tên mà báo cáo và test đang tham chiếu). Ghi việc đổi tên vào `legacy/README.md`.
2. **Công cụ**: `pyproject.toml` (Python ≥3.11; phụ thuộc pin phiên bản: numpy, pandas, scikit-learn, xgboost, matplotlib, joblib, fastapi, uvicorn, sqlalchemy≥2, alembic, pydantic≥2, pyjwt, argon2-cffi, httpx; nhóm `dev`: pytest, pytest-cov, hypothesis, ruff, mypy, pytest-playwright; nhóm `external`: pymysql). `Makefile` đủ các target ở AGENTS.md §4 (target chưa có nội dung thì in thông báo "chưa triển khai ở P?"), `.gitignore`, `.editorconfig`, `.env.example`, `README.md` khung (Vietnamese).
3. **Trích quy tắc nghiệp vụ** từ hai báo cáo Word thành `docs/rules/BR.md` (19 quy tắc, cột: mã, nội dung, trạng thái Chốt/Đề xuất/Cần chốt) và `docs/rules/UC.md` (10 use case; đặc tả đầy đủ UC01, UC02, UC07, UC09). Dùng `pandoc` hoặc `python-docx`. Chép **nguyên văn**, không diễn giải lại. Vẽ ERD 10 thực thể bằng Mermaid ở `docs/rules/ERD.md` (báo cáo gốc liệt kê: NguoiDung, KyNganSach, NhomChi, HanMuc, GiaoDich, GiaoDichPhienBan, DuBao, CanhBao, QuyetDinh, DoiChieuKy).
4. **Kiểm toán mâu thuẫn** → `docs/audit/INCONSISTENCIES.md`, bảng: ID | Vị trí (file + mục/slide/ô) | Phát biểu | Bằng chứng (lệnh `grep`/trích dẫn ngắn) | Mức độ | Phase sửa. **Hãy tự xác minh từng mục dưới đây bằng cách đọc file thật** (đánh dấu ✔ xác nhận hoặc ✘ không đúng), rồi tìm thêm mục khác:
   - I-01: hai báo cáo Word ghi **CatBoost**, notebook đã đổi sang **XGBoost** (có "Nhật ký thay đổi").
   - I-02: slide 8–9 dùng số 0,209 vs 0,219; 15,3% vs 22,6%; 89,6% vs 93,2%; "13/15 lần" — khớp `ket_qua*.json` của `thuc_nghiem.py` cũ, **mâu thuẫn** với kết luận báo cáo ("học máy phi tuyến không hơn hồi quy tuyến tính").
   - I-03: slide 8 nói mô hình không dùng hạn mức cho kết quả gần như giống nhau, nhưng báo cáo mục 9.7 thừa nhận **chưa** có đối chứng loại hạn mức khỏi đặc trưng.
   - I-04: `ket_qua.json`, `du_lieu_mo_phong.csv` đến từ bộ sinh cũ (không làm tròn, tỷ lệ vượt test 34,75% vs 34,5%) khác notebook mới.
   - I-05: báo cáo ghi dữ liệu "2023-01 đến 2024-12" nhưng CSV chỉ có kỳ từ 2023-04 (3 tháng đầu làm lịch sử).
   - I-06: `kiem_thu_nguyen_mau.js` hard-code đường dẫn `/mnt/user-data/outputs/nguyen-mau-ngan-sach.html`.
   - I-07: notebook ô "Gợi ý đọc kết quả" nói "các mô hình phi tuyến có lợi thế" trong khi kết quả và báo cáo 9.7 nói ngược lại.
   - I-08: notebook "Kết luận chung" nói học máy giúp cảnh báo "sớm hơn" quy tắc đơn giản, nhưng bảng RQ2 cho độ sớm của ngoại suy tuyến tính (15,7 ngày) và tỷ lệ lũy kế (15,1) **lớn hơn** các mô hình (14,1–14,8).
   - I-09: slide 10 ghi một sinh viên thực hiện; báo cáo tổng thể ghi "Nhóm thực hiện".
   - I-10: nguyên mẫu web dùng ngoại suy tuyến tính — phương pháp tệ nhất trong RQ1 — trong khi báo cáo khuyến nghị hồi quy tuyến tính/tỷ lệ lũy kế.
5. **Smoke test** `tests/test_smoke.py` để `make check` xanh trên khung rỗng. `make check` cũng chạy `scripts/check_legacy_untouched.py` (so checksum `legacy/`).
6. Khởi tạo git (nếu chưa), commit theo từng bước nhỏ.

## Tiêu chí hoàn thành
- [ ] `make setup && make check` xanh từ máy sạch.
- [ ] `legacy/CHECKSUMS.sha256` khớp; không file gốc nào bị sửa nội dung.
- [ ] `docs/rules/BR.md` có đúng 19 dòng BR01–BR19; `UC.md` có 10 UC.
- [ ] `docs/audit/INCONSISTENCIES.md` có ≥ 10 mục, mỗi mục có bằng chứng và trạng thái ✔/✘.
- [ ] Không con số kết quả nào bị thay đổi.

## Không được làm
Không sửa báo cáo/slide ở phiên này (để P7). Không "sửa" mâu thuẫn bằng cách chọn đại một phía; chỉ ghi nhận.
