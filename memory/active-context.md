# zkey/core — native (30/11 sáng)

ĐANG CÀI (30/11, Hà «Cài» lần 2): `35ee29a` build `e5437190…` — preedit + chốt máy gõ theo-TỪ; `disable`/`enable --trace` mã 0/0; `terminal_rewrite=true`; `accept-installed.sh` 5/5 GATE 0. Trace: `~/.local/state/zkey-native-ime/engine-trace.log`.

Đo 30/11 tự kiểm: lane Wayland thật (gnome-shell headless riêng + ptyxis GTK4 + `GTK_IM_MODULE=ibus`): `wayland-ptyxis` `tiếng việt` · `-off` nguyên văn · `wayland-vi` 5/5 · `wayland-burst` máy gõ nguyên văn; engine cũ ⇒ `tieêngếng vieêtệt`. Ma trận 15/15 harm 0; mã thoát ma trận đỏ khi lane đỏ.

CHỜ HÀ: đóng HẲN mọi cửa sổ ptyxis rồi mở lại (cửa sổ mở trước `ibus restart` gửi 0 phím tới IBus), gõ thử trong claude.
VIỆC KẾ: ssh (cùng đường pty); `native/tests/probe_terminal_tui.py` (thăm dò 24/11) giữ/bỏ; việc cũ: Hà gõ `ddaua`/`tieengs`/`mowis`, dataset.
Nền: KHÔNG. Luật: nhãn `zkey`, CẤM `cd` trần; gnome-shell riêng PHẢI có bus hệ thống giả.
