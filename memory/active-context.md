# zkey/core — native (03/12)

ĐANG CÀI (03/12, Hà «Cài»): `87a9cec` build `2db8f437…` — terminal sửa bằng MỘT commit = byte DEL + chữ mới (hiện ngay như gõ thường); `disable`/`enable --trace` 0/0; `terminal_rewrite=true`; `accept-installed.sh` 5/5. Ma trận 16/16 + `wayland-tmux` (bố cục của Hà) xanh. Trace: `~/.local/state/zkey-native-ime/engine-trace.log`.
Bản trước (preedit `e5437190…`): Hà 03/12 «Không gõ được gì» trong claude; `wayland-raw` ĐỎ `'tiếng '`.

Đo 30/11 tự kiểm: lane Wayland thật (gnome-shell headless riêng + ptyxis GTK4 + `GTK_IM_MODULE=ibus`): `wayland-ptyxis` `tiếng việt` · `-off` nguyên văn · `wayland-vi` 5/5 · `wayland-burst` máy gõ nguyên văn; engine cũ ⇒ `tieêngếng vieêtệt`. Ma trận 15/15 harm 0; mã thoát ma trận đỏ khi lane đỏ.

CHỜ HÀ: đóng HẲN mọi cửa sổ ptyxis rồi mở lại, gõ thử trong claude (vết engine: dòng `terminal edit erase=`).
VIỆC KẾ: ssh (cùng đường pty); `native/tests/probe_terminal_tui.py` (thăm dò 24/11) giữ/bỏ; việc cũ: Hà gõ `ddaua`/`tieengs`/`mowis`, dataset.
Nền: KHÔNG. Luật: nhãn `zkey`, CẤM `cd` trần; gnome-shell riêng PHẢI có bus hệ thống giả.
