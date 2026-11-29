# Chương 4. Nghiên cứu và ứng dụng Machine Learning

## 4.1. Bài toán và giao thức đánh giá

Tại ngày quan sát d của một kỳ, bài toán hồi quy là ước lượng tổng chi cuối kỳ từ hạn mức, lịch sử và khoản chi **đã biết**. Đầu ra của mô hình là dự báo điểm; khoảng dự báo biểu diễn độ bất định; cảnh báo là quyết định nghiệp vụ khi dự báo chạm một tỷ lệ θ của hạn mức. Ba đầu ra này có mục đích khác nhau: sai số dự báo nhỏ không tự bảo đảm ít báo sai, và khoảng dự báo có độ phủ chung tốt không tự bảo đảm độ phủ cho mọi nhóm chi.

Để tránh rò rỉ dữ liệu, mỗi đặc trưng tại d chỉ dùng giao dịch có ngày giao dịch ≤ d **và** ngày nhập ≤ d. Train được dùng để fit mô hình; validation dùng để hiệu chuẩn khoảng và chọn ngưỡng; test chỉ chấm phương án đã xác định. So sánh cặp dùng cùng kỳ và cùng tập test. Mỗi thực nghiệm lưu seed, kịch bản, phiên bản thư viện và kết quả để tái lập. Với dữ liệu mô phỏng, mọi kết luận **chỉ áp dụng cho các kịch bản đã tạo**.

![Pipeline nghiên cứu dự báo và cảnh báo](docs/report/final_figures/05_ml_pipeline.png)

Sơ đồ làm rõ chỗ giao nghiên cứu–nghiệp vụ: mô hình chỉ cung cấp thông tin; chính sách cảnh báo và việc người dùng phản hồi nằm ở quy trình khác. Đặc trưng as-of là điều kiện cần để một cảnh báo ở ngày 10 có thể được đánh giá trung thực sau này.

## 4.2. Thuật toán và thước đo

Linear Regression (LR) mô tả quan hệ tuyến tính và là lựa chọn dễ diễn giải. Random Forest (RF) kết hợp nhiều cây để học tương tác phi tuyến [5], còn XGBoost xây cây tuần tự nhằm giảm sai số còn lại [6]. Hai mô hình cây có khả năng học dạng dữ liệu phức tạp hơn nhưng dễ nhạy với phân phối, cỡ mẫu và cấu hình huấn luyện. Vì vậy, mô hình chủ động được chọn bằng **chi phí cảnh báo trên lưới đã định trước**, không chỉ từ một chỉ số WAPE hay một seed.

WAPE là tổng trị tuyệt đối sai số chia cho tổng chi thực [3]; giá trị thấp hơn nghĩa là dự báo điểm tốt hơn trên tập được chấm. Chi phí cảnh báo kết hợp báo sai và bỏ sót theo trọng số k. Độ phủ 80%/90% kiểm tra tỷ lệ kết quả thật nằm trong khoảng dự báo; Brier [4] và ECE [7] đánh giá xác suất. Khoảng tin cậy bootstrap theo hộ/tài khoản của **hiệu cặp** là bằng chứng cho so sánh trên cùng đơn vị. Phân tích theo seed kiểm tra độ ổn định khi dữ liệu mô phỏng thay đổi; một lần thắng không đủ để kết luận mô hình tốt hơn.

## 4.3. Kết quả đa kịch bản

Bảng sau báo **trung bình WAPE ngày 20** qua 20 seed tại σ=0,12; phần sau dấu ± là độ lệch chuẩn, **không phải khoảng tin cậy**. Lưới đầy đủ gồm 20 seed, ba mức nhiễu và bốn kịch bản (240 ô). S0 là kịch bản cơ sở; S1–S3 là các giả định bổ sung của đề tài.

| Kịch bản | LR | RF | XGBoost |
|---|---:|---:|---:|
| S0 | 5,10% ± 0,19% | 5,18% ± 0,19% | 5,16% ± 0,20% |
| S1 | 8,11% ± 0,42% | 6,32% ± 0,31% | 6,49% ± 0,34% |
| S2 | 5,15% ± 0,20% | 5,22% ± 0,22% | 5,24% ± 0,21% |
| S3 | 7,17% ± 0,38% | 7,22% ± 0,37% | 7,30% ± 0,37% |

![WAPE ngày 20 theo bốn kịch bản mô phỏng](docs/generated/e4_wape_day20_sigma012.png)

Biểu đồ làm rõ rằng thứ hạng thuật toán thay đổi theo dạng dữ liệu: S1 cho thấy mô hình cây có WAPE thấp hơn LR trong kịch bản dồn chi theo ngày; ở S0/S2/S3 không có cơ sở để tuyên bố mô hình cây luôn vượt LR. Kết quả phụ thuộc cách tạo dữ liệu, không ngoại suy sang hành vi chi tiêu thật. Thử loại thông tin hạn mức (E1) cũng cho thấy một kết quả đơn lẻ dễ gây hiểu nhầm: XGBoost A2 có WAPE trung bình thấp hơn A0 trên 20 seed, nhưng chỉ thắng 14/20 seed và kiểm định dấu hai phía p=0,115; kết luận cải thiện theo seed **chưa vững**.

Ở S1, σ=0,12, hiệu WAPE ngày 20 theo từng seed có CI bootstrap theo seed nằm dưới 0 cho cả RF−LR **[−0,018949; −0,016977]** và XGBoost−LR **[−0,017007; −0,015385]**. Cả hai thắng LR ở 20/20 seed, kiểm định dấu hai phía p=0,0000019. CI bootstrap theo hộ của từng ô cũng có cận trên dưới 0 ở 20/20 ô. Kết luận này chỉ áp dụng cho S1 và cấu hình mô phỏng đã thử; CI theo seed và CI theo hộ phản ánh hai nguồn biến thiên khác nhau.

Bảng chi phí k=3 tại cùng mức nhiễu cho thấy WAPE và chất lượng cảnh báo không đồng nhất. Ví dụ ở S1, mô hình cây có WAPE và chi phí thấp hơn LR, nhưng quyết định mô hình cho sản phẩm phải dựa trên **toàn lưới**, không chọn riêng kịch bản thuận lợi.

| Kịch bản | LR | RF | XGBoost |
|---|---:|---:|---:|
| S0 | 0,195 ± 0,023 | 0,211 ± 0,025 | 0,208 ± 0,023 |
| S1 | 0,243 ± 0,029 | 0,211 ± 0,023 | 0,207 ± 0,025 |
| S2 | 0,194 ± 0,024 | 0,205 ± 0,025 | 0,206 ± 0,023 |
| S3 | 0,288 ± 0,022 | 0,297 ± 0,027 | 0,300 ± 0,031 |

Chi phí cảnh báo k=3 trung bình trên toàn bộ 240 ô của lưới đầy đủ lần lượt là LR **0,226719**, RF **0,227042**, XGBoost **0,229693**. LR được chọn theo quy tắc đã khóa: chi phí thấp nhất, đồng thời là mô hình đơn giản hơn. Chênh lệch rất nhỏ nên không diễn giải là LR thống trị mọi kịch bản. Chính sách dùng ngưỡng θ của dự báo điểm được giữ vì chính sách xác suất chưa thỏa toàn bộ điều kiện CI đã định trước: cần thắng ở ít nhất hai trong ba mức nhiễu của cả S0 và S1, đồng thời không tệ hơn ở S2/S3. Ngưỡng được chọn trên validation, không dò trên test.

## 4.4. Khoảng dự báo, cảnh báo và hỗ trợ quyết định

Khoảng conformal chuẩn hóa [8] điều chỉnh thang sai số theo mức dự báo, nhằm hạn chế thiếu phủ ở nhóm dự báo cao. Trong đánh giá mô phỏng, độ phủ 90% ở thập phân vị dự báo cao nhất tại ngày 25 tăng từ **0,6425 lên 0,9025**; biến thể này đạt tiêu chí E6 đã khóa. Tuy nhiên, cùng validation tham gia fit thang và hiệu chuẩn phân vị, rồi mô hình điểm được fit lại, nên không tuyên bố có bảo đảm độ phủ hình thức trong mọi môi trường. E7 đo thêm ngoài S0 mà không thay mô hình hoặc chính sách.

Trong sản phẩm, mô hình chủ động là **LR**, chính sách cảnh báo là **θ**. Giao diện không chỉ hiện một con số: dự báo, hạn mức hiệu lực, khoảng bất định và lý do phát cảnh báo đặt cạnh nhau để người dùng cân nhắc. Quyết định xác nhận/bác bỏ/hoãn cùng các phiên bản dữ liệu được lưu cho đối chiếu. Đây là một hệ thống hỗ trợ ra quyết định (DSS), không phải công cụ tự quyết định hoặc cam kết ngăn được vượt ngân sách.
