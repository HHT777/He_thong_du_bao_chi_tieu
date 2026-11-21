# 001 — Môi trường và phạm vi P0

## Bối cảnh

Máy hiện có Python 3.11 qua `py -3.11`, nhưng lệnh `make` chưa có. P0 chỉ yêu cầu khung repo và kiểm toán; phần nghiệp vụ sẽ triển khai các phase sau.

## Lựa chọn

Dùng Python 3.11 trong `Makefile`, pin phiên bản phụ thuộc. Các target phase sau thông báo rõ chưa triển khai. Tài liệu BR/UC lấy nguyên văn từ `Bao_cao_do_an.docx` vì bảng ở báo cáo tổng thể rút gọn một số câu.

## Lý do và cách đảo ngược

Giữ được nguyên văn chi tiết và tránh tạo logic nghiệp vụ sớm. Có thể đổi trình gọi Python trong `Makefile` khi dùng hệ điều hành khác và đối chiếu lại từ hai bản Word.
