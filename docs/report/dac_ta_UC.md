### USE CASE 02.R: Xem / Tra cứu tài khoản khách thuê

| Thành phần         | Nội dung                                                                                                                                                                                     |
| ------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Mô tả**          | Cho phép Chủ trọ xem danh sách và thông tin chi tiết tài khoản của Khách thuê, bao gồm thông tin cá nhân và trạng thái tài khoản, nhằm kiểm tra tình trạng sử dụng tài khoản trong hệ thống. |
| **Tiền điều kiện** | - Chủ trọ đã đăng nhập thành công vào hệ thống.<br>- Tài khoản khách thuê đã tồn tại trong hệ thống.                                                                                         |
| **Hậu điều kiện**  | - Thông tin tài khoản khách thuê được hiển thị.<br>- Trạng thái tài khoản được hiển thị chính xác.                                                                                           |
| **Actor chính**    | Chủ trọ                                                                                                                                                                                      |
| **Actor phụ**      | Không                                                                                                                                                                                        |

#### Basic Flow

| Chủ trọ                                                   | Hệ thống                                                                                                                         |
| --------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------- |
| **1.** Chọn chức năng **"Quản lý tài khoản khách thuê"**. |                                                                                                                                  |
|                                                           | **2.** Hiển thị danh sách khách thuê và trạng thái tài khoản tương ứng.                                                          |
| **3.** Chọn xem chi tiết thông tin tài khoản Khách thuê.  |                                                                                                                                  |
|                                                           | **4.** Hiển thị chi tiết thông tin Khách thuê bao gồm: Mã khách thuê, họ và tên, số điện thoại, CCCD/CMND, trạng thái hoạt động. |

#### Alternative Flow

| Chủ trọ | Hệ thống |
| ------- | -------- |
|         |          |

#### Exception Flow

| Chủ trọ | Hệ thống |
| ------- | -------- |
|         |          |
