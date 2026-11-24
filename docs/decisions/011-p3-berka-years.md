# 011 — Năm chia tập và sàn Berka, khóa trước T1/T2

## Bối cảnh

Bổ sung cho [010](010-p3-berka-design.md) sau khi **chỉ kiểm tra dữ liệu nguồn**, chưa fit/chấm mô hình. Nguồn là `data/external/berka/trans.csv`, SHA-256 `0ddd7cf4dcf4ecba601683885bd5bfd77bddfae859408e3be74fae52e9238db7`. Số liệu kiểm tra có trong `artifacts/results/berka_source_inspection.json`.

## Khóa dữ liệu và chia tập

- File có **1.056.320** dòng từ 1993-01-01 đến 1998-12-31. Số dòng theo năm lần lượt: 1993 **28.205**, 1994 **91.628**, 1995 **133.022**, 1996 **196.779**, 1997 **284.409**, 1998 **322.277**; cả sáu năm đều có 12 tháng. Theo quy tắc 010: **train 1993–1996, validation 1997, test 1998**. Không chọn năm dựa trên WAPE/chi phí.
- Nhãn `type` ghi nợ là **`VYDAJ` và `VYBER`**. Trên các ngày chỉ có một giao dịch của tài khoản (và ngày trước cũng đơn lẻ), `VYDAJ` có 258.826/259.995 dòng làm số dư giảm đúng bằng `amount`; `VYBER` 9.592/9.597; `PRIJEM` 132.698/137.349 làm số dư tăng đúng bằng `amount`. Các dòng không khớp được giữ là bất định của kiểm tra tuần tự, không dùng để đổi nhãn. `operation` xác nhận `VYBER` đi với rút tiền, `VYDAJ` với chuyển đi/rút tiền/thẻ; không dùng `operation` để lọc phụ.
- Theo 010, sàn là phân vị thực nghiệm **10%** của `previous_three_mean` trên hàng có ít nhất 12 tháng lịch sử **trong train 1993–1996, trước khi lọc sàn**: **3.263,2 đơn vị tiền nguồn** (giá trị JSON float `3263.2000000000003`), từ **46.957** hàng ứng viên. Giữ hàng khi `previous_three_mean > 3263,2`; áp nguyên sàn này cho validation/test và cả bốn margin. Không tính lại theo năm sau, tài khoản test hoặc kết quả mô hình.

## Giới hạn và cách đảo ngược

Đây là dòng tiền ra tài khoản ngân hàng Séc, **không phải chi tiêu hộ gia đình có phân loại**; hạn mức vẫn là đại diện. Tháng không giao dịch được điền tổng bằng 0 theo 010. Nếu phát hiện sai sót trong dữ liệu/diễn giải nguồn, tạo quyết định và thực nghiệm phiên bản mới, không sửa khóa này sau khi thấy T1/T2.
