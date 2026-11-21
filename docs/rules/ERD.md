# ERD — 10 thực thể

Nguồn: `legacy/Bao_cao_do_an.docx`, mục mô hình dữ liệu. Quan hệ dưới đây là bản vẽ định hướng cho P4; khóa và bội số cần đối chiếu khi triển khai. Báo cáo nêu hình gốc mới vẽ 9 thực thể, thiếu `DoiChieuKy`.

```mermaid
erDiagram
    NguoiDung ||--o{ KyNganSach : so_huu
    NguoiDung ||--o{ NhomChi : tao
    KyNganSach ||--o{ HanMuc : co_phien_ban
    NhomChi ||--o{ HanMuc : co_han_muc_nhom
    KyNganSach ||--o{ GiaoDich : ghi_nhan
    NhomChi ||--o{ GiaoDich : phan_loai
    GiaoDich ||--o{ GiaoDichPhienBan : co_phien_ban
    KyNganSach ||--o{ DuBao : co_du_bao
    DuBao ||--o{ CanhBao : kich_hoat
    HanMuc ||--o{ CanhBao : duoc_dung
    CanhBao ||--o{ QuyetDinh : duoc_xu_ly
    KyNganSach ||--o| DoiChieuKy : dong_ky
```
