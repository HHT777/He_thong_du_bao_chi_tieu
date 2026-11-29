# Chương 1. Nhận diện thực trạng và phân tích quy trình vận hành

## 1.1. Hai hoạt động liên kết trong quản lý ngân sách

Một kỳ ngân sách bắt đầu bằng việc ước tính nguồn tiền và chọn mức chi có thể chấp nhận. Trong kỳ, giao dịch phát sinh qua tiền mặt, thẻ hoặc chuyển khoản; người quản lý ghi nhận, phân loại rồi đối chiếu với hạn mức. Hai hoạt động này phụ thuộc nhau: hạn mức tạo chuẩn để đánh giá khoản chi, còn lịch sử chi giúp điều chỉnh kế hoạch kỳ sau. Báo cáo đề tài ban đầu đã tách chúng thành hai quy trình; bản phân tích này kế thừa cấu trúc đó nhưng không giả định rằng từng bước đã được quan sát ở người dùng thật.

Các bên liên quan trong phạm vi nguyên mẫu là **chủ ngân sách** (nhập dữ liệu, đặt hạn mức và quyết định xử lý) và **hệ thống** (kiểm tra, tổng hợp, dự báo, lưu dấu vết). Đơn vị ngân hàng hay doanh nghiệp trong ví dụ tham chiếu ở báo cáo cũ không phải người dùng của nguyên mẫu. Đối tượng chính vẫn là cá nhân quản lý ngân sách theo kỳ.

## 1.2. AS-IS: lập kế hoạch và phân bổ ngân sách

Đầu vào của quy trình giả định là khoản tiền dự kiến có thể chi, khoản chi cố định, kinh nghiệm từ các kỳ trước và nhu cầu theo nhóm. Người quản lý tự tính phần còn lại, chia hạn mức theo nhóm, kiểm tra tổng rồi ghi kế hoạch vào sổ hoặc bảng tính. Điểm quyết định là tổng phân bổ có phù hợp với nguồn tiền dự kiến hay không; nếu không, người quản lý điều chỉnh và tính lại. Đầu ra là kế hoạch hạn mức của kỳ. Trường hợp lịch sử thiếu hoặc nguồn tiền thay đổi, phép phân bổ phải làm lại bằng tay.

![Quy trình lập kế hoạch AS-IS — giả thuyết phân tích](docs/report/final_figures/01_asis_ke_hoach.png)

Sơ đồ cho thấy thông tin lịch sử và phép kiểm tra tổng chưa nằm trong một luồng được kiểm soát. Đây là **khoảng cách thiết kế**, chưa phải số liệu về thời gian hoặc tỷ lệ sai sót. Báo cáo cũ đề xuất nhập thu nhập và đối chiếu với tiền khả dụng; nguyên mẫu hiện tại **chưa quản lý hai dữ liệu này như chức năng hoàn thành**. Vì vậy TO-BE của sản phẩm tập trung vào hạn mức tổng và hạn mức nhóm có phiên bản, còn phần thu nhập được giữ là hướng phát triển.

## 1.3. AS-IS: ghi nhận, theo dõi và kiểm soát chi tiêu

Đầu vào là giao dịch phát sinh, chứng từ hoặc lịch sử thanh toán và hạn mức đã chọn. Người quản lý tìm lại khoản chi, ghi ngày/số tiền/nhóm, cộng tổng đã chi rồi so với kế hoạch. Điểm quyết định thường đến **sau** khi tổng đã vượt: tiếp tục theo dõi hay tự điều chỉnh. Giao dịch không ghi lại hoặc ghi hai lần làm sai tổng; nhập muộn khiến bức tranh tại một ngày trong quá khứ khác dữ liệu đang có ở hiện tại. Đầu ra là tổng chi đã phát sinh, chưa có ước lượng đáng tin cậy cho cuối kỳ.

![Quy trình ghi nhận và kiểm soát AS-IS — giả thuyết phân tích](docs/report/final_figures/02_asis_kiem_soat.png)

Sơ đồ đặt bước tổng hợp sau ghi nhận, rồi mới so hạn mức. Ngay cả khi số đã chi còn dưới hạn mức, nhịp chi có thể dẫn đến vượt vào cuối kỳ. Do đó, chỉ đối chiếu chi hiện tại chưa giải quyết bài toán cảnh báo sớm. Đây là lý do nghiệp vụ để bổ sung dự báo theo mốc, không phải khẳng định học máy luôn chính xác hơn mọi quy tắc đơn giản.

## 1.4. Vấn đề, nguyên nhân và Gap Analysis

| Mã | Vấn đề và nguyên nhân khả dĩ ở AS-IS | Khoảng cách cần giải quyết |
|---|---|---|
| P1 | Ghi chép rời rạc, nhập thiếu hoặc trùng; chưa có kiểm tra tại điểm nhập | Dữ liệu tập trung, xác nhận nghi trùng và giữ lịch sử sửa |
| P2 | Tự cộng và phân loại, khó nối khoản chi với hạn mức hiệu lực | Tổng hợp theo kỳ/nhóm và đối chiếu có phiên bản |
| P3 | Đánh giá chủ yếu sau khi chi đã phát sinh; thiếu thông tin về cuối kỳ | Dự báo theo mốc, cảnh báo kèm căn cứ và khoảng bất định |
| P4 | Quyết định xử lý cảnh báo không được ghi lại cùng trạng thái dữ liệu | Lưu quyết định, thời điểm và truy vết đến dự báo/hạn mức |

Vấn đề P1–P4 là **giả thuyết cần xác minh bằng người dùng**, nhưng các khoảng cách này đủ rõ để thiết kế và kiểm thử một nguyên mẫu. Điểm cốt lõi là chuyển từ phép cộng cuối kỳ sang chuỗi thông tin: dữ liệu đã biết tại mốc → dự báo → cảnh báo → quyết định → đối chiếu sau kỳ. Chương tiếp theo dùng chính chuỗi đó để thiết kế TO-BE; lợi ích hành vi và hiệu quả kinh tế vẫn chưa được đo.
