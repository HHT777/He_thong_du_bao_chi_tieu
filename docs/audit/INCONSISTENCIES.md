# Kiểm toán mâu thuẫn P0

Đối chiếu trực tiếp file gốc trong `legacy/`. Vị trí `P`/`T`/`S` là đoạn/bảng/slide trong bản trích văn bản ở `docs/generated/` (sinh bằng `python scripts/extract_sources.py`); với notebook và mã là số dòng file. ✔ xác nhận nội dung cốt lõi của nhận định; ✘ là nhận định ban đầu không đúng nguyên dạng. Đây là ghi nhận nguồn cũ, **chưa** xác nhận lại kết quả thực nghiệm; chỉ áp dụng cho các kịch bản đã tạo.

| ID | Vị trí (file + mục/slide/ô) | Phát biểu | Bằng chứng ngắn / lệnh kiểm | Mức độ | Phase sửa |
| --- | --- | --- | --- | --- | --- |
| I-01 ✔ | Hai Word: `Bao_cao_do_an` P72, `Bao_cao_tong_the` P48; notebook dòng 32–60 | Báo cáo dùng CatBoost; notebook mới thay bằng XGBoost. | `rg -n 'CatBoost' docs/generated/Bao_cao*.txt`; notebook: `Nhật ký thay đổi: CatBoost → XGBoost`. | Cao | P1, P7 |
| I-02 ✔ (chỉnh vị trí: số ở slide 9) | Slide 8–9, `S8O3`, `S9O3`; báo cáo chi tiết P82, P95 | Slide kết luận học máy nhỉnh hơn và nêu 0,209/0,219, 15,3%/22,6%, 89,6%/93,2%, 13/15; báo cáo kết luận mô hình phi tuyến không hơn hồi quy tuyến tính. | `legacy/ket_qua.json`: `rq2.ml\|3.cost=0.20875`, `ratio\|3.cost=0.21875`, `far=0.15326/0.22605`, `recall=0.89568/0.93165`; 13/15 hàng trong `ket_qua_do_nhay.json` có chi phí ML thấp nhất. Slide S9O3 khớp sau làm tròn; P82 kết luận khác. | Cao | P1, P7 |
| I-03 ✔; P2d phân tích seed | Slide 8 `S8O3`; báo cáo chi tiết mục 9.7 P101 | Slide khẳng định đối chứng bỏ hạn mức, báo cáo nói chưa có. | Slide: `Mô hình không dùng hạn mức...`; P101: `không có đối chứng loại hạn mức khỏi đặc trưng`. A0/A1/A2 đã chạy 20 seed S0; XGB A2 có WAPE trung bình thấp hơn nhưng thắng 14/20 seed, p dấu=0,115318 nên cải thiện chưa vững theo kiểm định dấu (`artifacts/results/p2c_seed_analysis.json`). A2 vẫn dùng avg3 làm mẫu số; chưa có đối chứng dữ liệu thực. | Cao | P2d, P7 |
| I-04 ✔ | `ket_qua.json` `chinh.ti_le_vuot_test`; hai CSV, dòng đầu; notebook ô cấu hình dòng 88, 302–304 | JSON/CSV cũ dùng số tiền chưa làm tròn và tỷ lệ vượt test 34,75%; notebook mới làm tròn, báo cáo 34,5%. | JSON: `0.3475`; CSV cũ `L=8416219.184`, CSV mới `Hạn mức tháng=8400000`; notebook: `LAM_TRON_NGAY = 50_000`; báo cáo T3R10: `34,5%`. | Cao | P1, P7 |
| I-05 ✔ (diễn đạt chính xác: 24 tháng sinh, 21 tháng xuất) | Báo cáo chi tiết T3R2; notebook ô sinh dữ liệu dòng 85; CSV tiếng Việt cột `Kỳ (năm-tháng)` | Báo cáo ghi 2023-01 đến 2024-12; file xuất chỉ có kỳ từ 2023-04 đến 2024-12. | CSV dòng đầu `2023-04`, dòng cuối `2024-12`, 4200 dòng; 200 hộ × 21 kỳ. Ba tháng đầu dùng làm lịch sử. | Trung bình | P1, P7 |
| I-06 ✔ | `kiem_thu_nguyen_mau.js` dòng 1 | Test nguyên mẫu khóa đường dẫn tuyệt đối máy khác. | `rg -n 'mnt/user-data' legacy/kiem_thu_nguyen_mau.js` → `/mnt/user-data/outputs/nguyen-mau-ngan-sach.html`. | Trung bình | P5, P6 |
| I-07 ✔; P2c đã đo | Notebook ô “Gợi ý đọc kết quả” dòng 1716–1717; ô RQ1 dòng 1179; báo cáo mục 9.7 P98 | Gợi ý nói mô hình phi tuyến có lợi thế, trong khi kết quả không ủng hộ so với baseline tuyến tính. | Notebook: `các mô hình phi tuyến có lợi thế`; dòng 1179: `XGBoost không vượt baseline tuyến tính`; P98: `hồi quy tuyến tính ... không kém`. Lưới `artifacts/results/e4_robustness.json` 240/240 cho lợi thế WAPE có điều kiện ở S1; `artifacts/results/p2c_seed_analysis.json` cho CI theo seed. E5 chọn LR theo chi phí k=3 toàn lưới. | Cao | P2c, P7 |
| I-08 ✔; P2c chưa xác nhận độ sớm | Notebook ô “Kết luận chung” dòng 1728–1730; bảng RQ2 dòng 1406–1410 | Kết luận học máy cảnh báo sớm hơn quy tắc đơn giản, nhưng độ sớm trung bình của hai quy tắc lớn hơn các mô hình. | Bảng cũ: tuyến tính 14.179, XGBoost 14.824, ngoại suy 15.683, tỷ lệ lũy kế 15.059 ngày. E4 đủ 240 ô: `artifacts/results/select_active.json` chọn LR/θ; CI theo hộ của xác suất−θ ở S3 σ=0,18 chứa 0, nên không đạt quyết định 006. Chưa có CI cặp trực tiếp về thời gian dẫn so với quy tắc đơn giản. | Cao | P2c, P7 |
| I-09 ✔ | Slide 10 `S10O2`; báo cáo tổng thể P11 | Slide ghi một sinh viên, báo cáo tổng thể ghi “Nhóm thực hiện”. | `rg -n 'S10O2|Nhóm thực hiện' docs/generated/Slide_do_an.pptx.txt docs/generated/Bao_cao_tong_the_quan_ly_ngan_sach.docx.txt`. | Thấp | P7 |
| I-10 ✔ | HTML nguyên mẫu `runFc()` dòng 68, phần giới thiệu dòng 90; báo cáo chi tiết mục 9.7 P98 | Nguyên mẫu dùng ngoại suy tuyến tính; báo cáo đề xuất hồi quy tuyến tính hoặc tỷ lệ lũy kế để tích hợp trước. | HTML: `f=cum(d)/d*30`; P98: `hồi quy tuyến tính hoặc phương pháp tỷ lệ lũy kế điển hình`. WAPE ngày 10 của ngoại suy là 15,3% theo P82. | Trung bình | P5, P7 |
| I-11 ✔ (thêm P2) | Notebook ô RQ2; báo cáo cũ; `artifacts/results/reproduction.json` | Số vàng XGBoost k=3 là 124 kỳ báo sai, 20 kỳ bỏ sót; lần tái lập cùng venv là 122 và 21. Tài liệu mới phải dùng số sinh từ JSON. | `legacy_reference.k3.xgb` và `env_baseline.k3.xgb` trong `artifacts/results/reproduction.json`; `artifacts/results/p1_drift_diagnosis.json` chứng minh port trùng notebook trong cùng venv. | Cao | P2, P7 |
| I-12 ✔ (trước là I-11) | Hai báo cáo Word, bảng BR13 | Bản tổng thể bỏ điều kiện phát lại cụ thể 5% có ở bản chi tiết; trạng thái cả hai đều Cần chốt. | Báo cáo chi tiết T1R14: `tăng thêm 5%`; tổng thể T9R14: `điều kiện phát lại cần chốt`. | Trung bình | P4, P7 |
| I-13 ✔ (trước là I-12) | Báo cáo chi tiết P54 | Văn bản nói mô hình 10 thực thể nhưng hình gốc chỉ vẽ 9, thiếu `DoiChieuKy`. | P54: `Hình 3 vẽ 9 thực thể; DoiChieuKy ... không vẽ trong hình`. | Trung bình | P4, P7 |

Các lệnh `rg` chỉ định vị bằng chứng trong bản trích; có thể mở chính file Word/PPTX/notebook để xác minh nguyên văn. Không sửa số liệu hay file trong `legacy/`; kết luận P2 mới được ghi riêng trong `docs/generated/rq_summary.md`.

## Trạng thái theo hồ sơ P7

Các mục dưới đây phân biệt việc hiệu chỉnh bản báo cáo mới với mâu thuẫn còn nguyên trong tài liệu lịch sử. “Đã xử lý” không có nghĩa là nội dung `legacy/` đã thay đổi.

| ID | Trạng thái hiện tại | Bằng chứng / việc còn lại |
| --- | --- | --- |
| I-01 | Đã xử lý trong kết quả mới; nguồn cũ còn nguyên | Báo cáo P7 dùng XGBoost và số trong JSON; CatBoost chỉ được giữ ở nhật ký nguồn lịch sử. |
| I-02 | Còn tồn tại trong nguồn lịch sử | Khác biệt giữa slide và báo cáo cũ không được sửa trong `legacy/`; khi trích dẫn phải ưu tiên JSON và CI hiện hành. |
| I-03 | Đã xử lý phần diễn giải kết quả | `docs/generated/rq_summary.md` ghi A2/XGB thắng 14/20 seed, p dấu 0,115318; chưa có đối chứng dữ liệu thật loại avg3. |
| I-04 | Còn tồn tại trong CSV/JSON lịch sử | Bản mới phải truy số qua `docs/generated/NUMBERS.json`; chưa đồng nhất hay sửa file legacy. |
| I-05 | Còn tồn tại trong khoảng thời gian dữ liệu cũ | Báo cáo mới cần phân biệt 24 tháng sinh với 21 tháng có dòng xuất; nguồn cũ được giữ nguyên. |
| I-06 | Chưa xác nhận đã xử lý | Đường dẫn tuyệt đối còn trong nguyên mẫu lịch sử; cần kiểm tra lại khi đưa nguyên mẫu vào sử dụng. |
| I-07 | Đã xử lý trong diễn giải P2/P7 | `docs/generated/rq_summary.md` trình bày lợi thế theo kịch bản/seed và không khẳng định thắng chung; E5 vẫn chọn LR. |
| I-08 | Còn tồn tại | Chưa có CI cặp về thời gian dẫn so với quy tắc đơn giản; không kết luận mô hình cảnh báo sớm hơn. |
| I-09 | Còn tồn tại, chờ nhóm xác nhận | Thông tin cá nhân và nhóm để TODO trong `docs/report/project_meta.yaml`; không tự điền. |
| I-10 | Còn tồn tại trong lựa chọn phương pháp nguyên mẫu | Ngoại suy tuyến tính của nguyên mẫu khác mô hình/đề xuất trong báo cáo; không đồng nhất hai cách. |
| I-11 | Đã xử lý trong tái lập hiện hành | Báo cáo dùng `env_baseline` trong `artifacts/results/reproduction.json`; `legacy_reference` chỉ để đối chiếu lịch sử. |
| I-12 | Còn trạng thái cần chốt | Điều kiện phát lại vẫn là tham số cấu hình theo quyết định; không diễn đạt như chính sách đã được người dùng chốt. |
| I-13 | Đã xử lý trong tài liệu cấu trúc mới | ERD/từ điển sinh từ metadata có 10 bảng nghiệp vụ; hình cũ 9 thực thể vẫn là bằng chứng lịch sử. |

Tài liệu chưa được nhóm xác nhận hoặc cần kiểm tra nguồn ngoài vẫn được đánh dấu riêng; mục tham khảo `verified: false` không được xem là đã xác minh ở bước này.
