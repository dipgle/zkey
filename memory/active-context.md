# zkey/core — native (03/12)

ĐANG CÀI (30/11): `35ee29a` build `e5437190…` — bản PREEDIT: Hà 03/12 «Không gõ được gì» trong claude; cổng `wayland-raw` chứng minh ĐỎ (`'tiếng '`, từ đang gõ không bao giờ tới chương trình). Trace: `~/.local/state/zkey-native-ime/engine-trace.log`.
MỚI 03/12 (chưa cài): terminal sửa bằng MỘT commit = byte DEL + chữ mới (hiện ngay như gõ thường); ma trận 16/16 + `wayland-tmux` (bố cục của Hà) xanh. CẦN HÀ DUYỆT CÀI.

Đo 30/11 tự kiểm: lane Wayland thật (gnome-shell headless riêng + ptyxis GTK4 + `GTK_IM_MODULE=ibus`): `wayland-ptyxis` `tiếng việt` · `-off` nguyên văn · `wayland-vi` 5/5 · `wayland-burst` máy gõ nguyên văn; engine cũ ⇒ `tieêngếng vieêtệt`. Ma trận 15/15 harm 0; mã thoát ma trận đỏ khi lane đỏ.

CHỜ HÀ: duyệt cài bản 03/12; sau cài đóng HẲN mọi cửa sổ ptyxis rồi mở lại, gõ thử trong claude.
VIỆC KẾ: ssh (cùng đường pty); `native/tests/probe_terminal_tui.py` (thăm dò 24/11) giữ/bỏ; việc cũ: Hà gõ `ddaua`/`tieengs`/`mowis`, dataset.
Nền: KHÔNG. Luật: nhãn `zkey`, CẤM `cd` trần; gnome-shell riêng PHẢI có bus hệ thống giả.
