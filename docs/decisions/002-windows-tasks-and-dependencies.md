# 002 — Lệnh Windows và phiên bản phụ thuộc

## Bối cảnh

P0 dùng Make và pin build backend `setuptools==75.8.2`; máy Windows không có Make và pip trong sandbox không truy cập được nguồn gói. P0 cũng để `pytest` marker trong cấu hình riêng với lệnh Make.

## Lựa chọn

Giữ pin chính xác các phụ thuộc chạy thực nghiệm. Đã kiểm tra trang phát hành PyPI cho toàn bộ bản pin ở `pyproject.toml`: tất cả đều tồn tại. Với bốn gói số liệu chính, [numpy 2.2.3](https://pypi.org/project/numpy/2.2.3/), [pandas 2.2.3](https://pypi.org/project/pandas/2.2.3/), [scikit-learn 1.6.1](https://pypi.org/project/scikit-learn/1.6.1/) có wheel Windows CPython 3.11/3.12; [xgboost 2.1.4](https://pypi.org/project/xgboost/2.1.4/) có wheel Python 3 Windows x86-64. Nới build backend thành `setuptools>=68`, bỏ `wheel` khỏi yêu cầu build trực tiếp. Gom lệnh vào `scripts/tasks.py` dùng thư viện chuẩn, Makefile chỉ chuyển tiếp.

## Lý do

Giữ phiên bản thực nghiệm tái lập được; tránh khóa một bản build backend khi môi trường gói không đầy đủ. Không suy ra rằng pip đã cài thành công: khả năng truy cập PyPI bằng công cụ tra cứu khác với khả năng pip truy cập từ sandbox. Chưa xác nhận cài đặt toàn bộ cây phụ thuộc trên Python 3.12.

## Cách đảo ngược

Nếu cần khóa toàn bộ môi trường phát hành, tạo lockfile sau khi `setup` chạy được trên Python 3.11 và 3.12; giữ `tasks.py` làm lối chạy chung.
