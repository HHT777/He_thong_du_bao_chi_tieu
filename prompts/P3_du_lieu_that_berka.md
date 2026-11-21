# P3 — Kiểm chứng ngoài mô phỏng bằng dữ liệu ngân hàng thật công khai (Berka / PKDD'99)

**Mục tiêu:** đánh giá cùng quy trình dự báo/cảnh báo trên dữ liệu **thật** để biết kết quả mô phỏng có "chuyển giao" được không. Đây là bước kiểm chứng ngoại suy, **không phải** bằng chứng về chi tiêu hộ gia đình.

## Thông tin nguồn (đã kiểm tra)
Berka/PKDD'99 Financial: giao dịch ngân hàng Séc **thật, đã ẩn danh**, 01/1993–12/1998, ~4.500 tài khoản, ~1,09 triệu dòng, 8 bảng (bảng `trans`: `trans_id, account_id, date, type, operation, amount, balance, k_symbol, bank, account`). Mỗi tài khoản trung bình chỉ ~52 giao dịch/năm (**thưa**), không có mô tả/phân loại chi tiêu. Nhà soạn: Petr Berka & Marta Šochorová. Tải qua MariaDB công khai của CTU Relational Repository: host `relational.fel.cvut.cz`, port 3306, user `guest`, mật khẩu `ctu-relational`, database `financial`; xuất bảng `trans`. **Hãy tự kiểm tra tên cột và giá trị `type`/`operation` thực tế trước khi code** (bản gốc dùng ngày `YYMMDD`, bản CTU có thể là kiểu DATE); không dựa vào trí nhớ.

## Việc cần làm
1. `scripts/download_berka.py` (tùy chọn, dùng nhóm phụ thuộc `external`/pymysql): tải bảng `trans` về `data/external/berka/trans.csv`. **Môi trường có thể không có mạng**: nếu lỗi, in hướng dẫn tải thủ công và thoát bình thường (exit 0 với thông báo rõ). Không commit dữ liệu thô (`.gitignore`).
2. `src/ngansach/data/berka.py`: loader chịu được cả hai định dạng ngày; `monthly_outflow_table(trans)`: với mỗi (tài khoản, tháng) lấy **các giao dịch ghi nợ** (dòng tiền ra; xác định giá trị `type` ghi nợ từ dữ liệu thật) → lũy kế đến ngày 5,10,15,20,25,30 (clip theo số ngày trong tháng) và tổng tháng. Module này **không được import** từ `app/` lúc chạy sản phẩm.
3. **Hạn mức đại diện (proxy budget)** vì dữ liệu thật không có ngân sách: `L(m) = round(mean(chi ra các tháng m-3..m-1) × (1+margin))`, `margin` mặc định 0,05, độ nhạy {0; 0,05; 0,10; 0,15}. Chỉ dùng quá khứ (nhân quả). Lọc tài khoản: có ≥ 12 tháng lịch sử, trung bình chi 3 tháng trước > ngưỡng sàn do bạn chọn sau khi xem phân phối (ghi vào `docs/decisions/`). Kỳ "vượt" = tổng chi tháng > L.
4. Dùng **cùng** hàm đặc trưng/mô hình/chấm điểm của P1–P2. Chia theo thời gian lịch (huấn luyện các năm đầu, kiểm định năm kế, kiểm tra năm cuối còn đủ dữ liệu); bootstrap theo **tài khoản**.
5. Hai thí nghiệm: **T1** huấn luyện trên Berka (chia thời gian); **T2** huấn luyện trên mô phỏng S0 rồi áp dụng *nguyên trạng* lên Berka (chuyển giao zero-shot; đặc trưng dạng tỷ lệ nên tương thích). Báo cáo WAPE, chi phí k=2/3/5, ECE/Brier, độ phủ khoảng, kèm baseline.
6. `docs/data_card_berka.md`: nguồn, trích dẫn, điều khoản (yêu cầu người dùng tự kiểm tra điều khoản trên trang nguồn), giới hạn (thưa, ngân hàng Séc thập niên 90, dòng tiền ra gồm cả lệnh thanh toán định kỳ, không phân loại, ngân sách là đại diện), cách tái lập.
7. Xuất `artifacts/results/external_berka.json` với `data_source: "real_public_bank_outflow_proxy_budget"`, `status: "ok" | "data_not_available"`.

**Nếu không tải được dữ liệu:** hoàn thiện toàn bộ mã + test bằng một fixture nhỏ do test tự sinh (gắn nhãn `SYNTHETIC_FIXTURE`), đặt `status: "data_not_available"` và **không in bất kỳ số liệu kết quả nào**. Tuyệt đối không bịa hay ước lượng kết quả Berka.

## Tiêu chí hoàn thành
- [ ] Loader + bảng tháng có test trên fixture (định dạng ngày cả hai kiểu, ngày cuối tháng, tháng thiếu giao dịch).
- [ ] Test chứng minh hạn mức đại diện chỉ dùng dữ liệu trước tháng m (nhân quả).
- [ ] `docs/generated/external_validation.md` (tiếng Việt) nêu trung thực: học máy có/không có lợi thế, mô phỏng có/không chuyển giao, và **mọi giới hạn** ở trên. Không viết "chứng minh hiệu quả trên hộ thực tế".
- [ ] Nếu có dữ liệu: bảng độ nhạy theo `margin`.

## Không được làm
Không dùng nhãn "chi tiêu hộ gia đình". Không điều chỉnh margin/bộ lọc để kết quả đẹp hơn (chỉ báo cáo cả dải độ nhạy).
