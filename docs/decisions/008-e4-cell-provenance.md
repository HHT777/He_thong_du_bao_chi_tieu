# 008 — Giữ provenance khi nối lưới E4 với checkpoint P2b

## Bối cảnh

18 ô E4 quick đã hoàn tất và có `git_sha=3f46b961af2de199f8ae06da5867532755cced73`. Sau đó nhánh `p2` có thêm commit E1, E3, tài liệu và quyết định 007; các file tính toán E4 không đổi (`git diff --name-only 3f46b96 HEAD -- experiments/e4_robustness.py src/ngansach/evaluation/policy.py src/ngansach/models/probabilistic.py src/ngansach/experiment.py src/ngansach/sim/scenarios.py src/ngansach/evaluation/alerts.py src/ngansach/evaluation/paired.py src/ngansach/features.py src/ngansach/splits.py src/ngansach/models/registry.py` cho đầu ra rỗng trước thay đổi provenance này). Người dùng cấm `--force` trên ô đã đạt và yêu cầu từ chối tổng hợp nếu SHA các ô khác nhau.

## Lựa chọn

`git_sha` trong **ô E4** là SHA tham chiếu mã tính toán của 18 ô quick. Ô mới lấy giá trị này từ một checkpoint quick hợp lệ, ghi thêm `execution_git_sha` là HEAD lúc thực thi để không giấu ngữ cảnh. Cả hai trường được giữ trong JSON. Logic sinh dữ liệu, huấn luyện, dự báo, hiệu chuẩn, chấm điểm, seed, σ và kịch bản không thay đổi. Tổng hợp E4 từ chối nếu các ô có nhiều giá trị `git_sha`; không hợp thức hóa tập kết quả trộn phiên bản.

Quy tắc này chỉ dùng khi các file tính toán E4 tiếp tục tương đương commit tham chiếu; nếu mã tính toán đổi, dừng và tạo lưới mới với quyết định mới, không tái dùng checkpoint cũ. Quyết định 007 và quy tắc 005/006 giữ nguyên.

## Cách đảo ngược

Khi cần một implementation SHA mới, chạy lại toàn bộ 240 ô trong nhánh/worktree riêng theo quyết định mới và thay toàn bộ checkpoint như một phiên bản kết quả mới; không sửa `git_sha` của file cũ bằng tay.
