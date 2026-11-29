# Kịch bản trình bày demo 7 phút

| Thời gian | Thao tác và lời dẫn | Phương án dự phòng |
| --- | --- | --- |
| 0:00–0:40 | Giới thiệu mục tiêu: theo dõi ngân sách theo kỳ, dự báo theo mốc và lưu vết quyết định. Nêu dữ liệu hiển thị là mô phỏng. | Nếu máy chưa sẵn sàng, mở ảnh trong `docs/screenshots/` và nói rõ đây là ảnh chụp, không phải chạy trực tiếp. |
| 0:40–1:20 | Chạy `.\.venv\Scripts\python.exe scripts/tasks.py demo`; mở URL cục bộ, chọn “Vào bằng tài khoản demo”. | Nếu server chưa lên, kiểm tra log migrate; không xóa DB thật. Chuyển sang ảnh chụp và nêu lỗi. |
| 1:20–2:10 | Dashboard: chỉ bốn KPI, biểu đồ lũy kế, dải khoảng và nhãn “Dữ liệu mô phỏng”. | Nếu không có mạng, demo vẫn chạy localhost. Nếu API trả lỗi/429, đợi cửa sổ giới hạn rồi thử một lần; không spam nút. |
| 2:10–3:00 | Giao dịch: nhập một khoản, chỉ ra ngày giao dịch/ngày nhập; giải thích nghi trùng và yêu cầu xác nhận. | Nếu phiên bị mất, đăng nhập lại; nếu dữ liệu không đồng nhất, dùng nút làm lại demo sau xác nhận. |
| 3:00–4:00 | Sang các mốc và xem dự báo/cảnh báo kèm giải thích; bác bỏ thiếu lý do bị chặn, sau đó nhập lý do để thực hiện quyết định. | Nếu cảnh báo không xuất hiện do dữ liệu/mốc, không sửa seed tại chỗ; mở ảnh/dashboard đã ghi nhận và nói rõ giới hạn dữ liệu demo. |
| 4:00–5:10 | Điều chỉnh hạn mức để cho thấy phiên bản mới; đóng kỳ và so sánh hai định nghĩa vượt của BR18. | Nếu API không phản hồi, không tuyên bố thao tác thành công; dùng phần đối chiếu trong tài liệu và chỉ rõ demo trực tiếp bị gián đoạn. |
| 5:10–6:10 | Mở truy vết, chỉ thứ tự thời gian và bản ghi bất biến; mở Lab để phân biệt mô phỏng, Berka và quyết định LR active. | Không có mạng ngoài không ảnh hưởng dữ liệu cục bộ; nếu session hết hạn, quay về đăng nhập rồi tiếp tục. |
| 6:10–7:00 | Tóm tắt giới hạn: mô phỏng chỉ áp dụng kịch bản đã tạo; Berka là dòng tiền ra tài khoản, không phải chi tiêu hộ; chưa chứng minh lợi ích kinh tế. | Kết thúc bằng `docs/generated/rq_summary.md` và `docs/generated/external_validation.md` nếu thao tác UI không sẵn sàng. |

Lệnh trong PowerShell:

```powershell
$env:DEMO_MODE = "true"
.\.venv\Scripts\python.exe scripts/tasks.py demo
```

