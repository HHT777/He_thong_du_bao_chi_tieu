# 024 — Phụ thuộc sinh đầu vào báo cáo

PyYAML và Jinja2 được khai báo trong nhóm `dev` vì công cụ báo cáo là công cụ phát triển/tái tạo tài liệu, không phải phụ thuộc runtime của ứng dụng. Dùng các khoảng `PyYAML>=6,<7` và `Jinja2>=3.1,<4`; không ghim bản vá do không kiểm tra được PyPI ngoại tuyến. `setup` đã cài nhóm `.[dev]`, nên không cần đổi lệnh cài. Có thể đảo ngược bằng cách chuyển hai gói sang nhóm `report` và cập nhật setup khi muốn tách công cụ tài liệu.
