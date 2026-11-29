# Những gì chưa có bằng chứng hoặc chưa thực hiện

| Mục | Tình trạng đúng bằng chứng | Ảnh hưởng/cách xử lý |
|---|---|---|
| Khảo sát thực địa về giả định bộ sinh | Không tìm thấy khảo sát xác nhận phân phối lognormal, mùa vụ, spike/streak hay ba σ | Gọi đúng là giả định mô phỏng; nếu muốn khẳng định đại diện thực tế cần nghiên cứu mới |
| EDA có hệ thống **trước** khi chọn mô hình | Có đồ thị E1–E4 và chẩn đoán độ phủ mốc 25; không có bằng chứng bộ EDA trong gói này đã được dùng trước quyết định 005/006 | Ghi rõ EDA bổ sung hậu nghiệm; không viết lại lịch sử nghiên cứu |
| Giao dịch mô phỏng riêng lẻ, loại chi và ngày nhập | Generator chỉ có tổng hợp chi ngày 30 ô/kỳ, không có bản ghi giao dịch thô/`entered_day` | Không tính số giao dịch hoặc tỷ lệ nhập muộn từ mảng này; BR06 nhập muộn kiểm bằng fixture/sản phẩm |
| Dataset người dùng và kết quả hành vi/kinh tế | Không có thử nghiệm thực địa trên người dùng, thời gian thao tác hay tiền tiết kiệm | Chỉ báo cáo tính năng và kết quả dự báo/cảnh báo, không hứa giảm vượt ngân sách |
| Độ đúng của một số giả định nghiệp vụ trong S1–S3 | Là giả định đề tài, chưa được so với dữ liệu ngân sách có phân loại | Không ngoại suy hiệu WAPE/chi phí ra toàn bộ hộ gia đình |
| Số lần fit/tổng thời gian fit chính xác toàn nghiên cứu | Không có một log tập trung bao mọi lần fit, hiệu chuẩn, chạy lại | Có thể instrument trong nghiên cứu mới; không suy từ 240 ô E4 |
| Xác nhận độc lập active LR | E4 test tham gia quy tắc chọn active; Berka là loại dữ liệu khác và dùng hạn mức đại diện | Cần tập ngân sách thật chưa từng tham gia chọn để đánh giá cuối |
| Bảo đảm độ phủ conformal hình thức | E6 fit scale và phân vị trên cùng validation; active LR fit lại train+validation | Chỉ nói độ phủ thực nghiệm, không nhận bảo đảm phân phối tự do |
| Độ trễ nhập giao dịch Berka | CSV nguồn không có ngày nhập riêng | Không đo được BR06 nhập muộn trên Berka thật |
| Định nghĩa chi tiêu/hạn mức Berka | Dòng tiền ra có rút tiền/chuyển khoản; hạn mức là proxy từ lịch sử | Không gọi là chi tiêu hộ gia đình có phân loại hay ngân sách tự đặt |
| Nguyên nhân mô hình cây hơn LR trên Berka | Có khoản cố định lặp lại, nhưng chưa có phép ablation nhân quả | Chỉ là giả thuyết, không kết luận nguyên nhân |
| Tham số/seed mới từ nhiệm vụ này | Không có; EDA dùng seed cấu hình mặc định, không fit model | Không thay quyết định 005/006/007 hoặc kết quả E1–E7 |
| Quyền phân phối Berka | Chưa xác minh đầy đủ điều khoản từ nguồn CTU tại thời điểm đóng gói | Không đưa dữ liệu thô hay mẫu tài khoản thật vào ZIP; người dùng kiểm tra nguồn trước khi chia sẻ |

**Mâu thuẫn cần lưu ý khi sửa Word:** (1) gọi 144.000 ô ngày là “giao dịch” là sai với `generator.py`; (2) xem EDA bổ sung như công việc tiền mô hình là sai lịch sử; (3) nói LR tốt nhất ở Berka trái với `external_berka.json`; (4) nói khoảng 90% được bảo đảm hình thức trái giới hạn E6; (5) coi `cost` là VND là sai với `evaluation/alerts.py`; (6) gọi E4 là test độc lập của active LR là không đúng vì nó đã tham gia chọn model. Gói hiện tại đã tránh các cách diễn đạt đó.
