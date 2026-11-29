# zkey/core — native (30/11 sáng)

ĐANG CÀI: engine preedit `c32efcdf…` (commit `bef035b`, cài 30/11 01:1x, Hà «Cài»), `terminal_rewrite=true`. Trace: `~/.local/state/zkey-native-ime/engine-trace.log`.
CHƯA CÀI: `35ee29a` (build `e5437190…`) — chốt máy gõ theo-TỪ (bản đang cài cắt đôi từ khi terminal bận vẽ: đo vi 1/5 `tiếng viêtj`). Lần cài lại bị classifier chặn (`native-ime.py disable`) ⇒ CHỜ HÀ DUYỆT cài.

Đo 30/11 tự kiểm: lane Wayland thật (gnome-shell headless riêng + ptyxis GTK4 + `GTK_IM_MODULE=ibus`): `wayland-ptyxis` `tiếng việt` · `-off` nguyên văn · `wayland-vi` 5/5 · `wayland-burst` máy gõ nguyên văn; engine cũ ⇒ `tieêngếng vieêtệt`. Ma trận 15/15 harm 0; mã thoát ma trận đỏ khi lane đỏ.

CHỜ HÀ: (1) duyệt cài `35ee29a`; (2) sau cài: đóng HẲN mọi cửa sổ ptyxis rồi mở lại (cửa sổ mở trước `ibus restart` gửi 0 phím tới IBus).
VIỆC KẾ: ssh (cùng đường pty); `native/tests/probe_terminal_tui.py` (thăm dò 24/11) giữ/bỏ; việc cũ: Hà gõ `ddaua`/`tieengs`/`mowis`, dataset.
Nền: KHÔNG. Luật: nhãn `zkey`, CẤM `cd` trần; gnome-shell riêng PHẢI có bus hệ thống giả.
