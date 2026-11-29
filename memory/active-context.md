# zkey/core — native (30/11)

ĐÃ CÀI 30/11 01:1x (Hà «Cài»): engine preedit `c32efcdf…` (commit `bef035b`), `terminal_rewrite=true`, `accept-installed.sh` 5/5. Trace: `~/.local/state/zkey-native-ime/engine-trace.log`.

Terminal: từ đang ghép = preedit (mode COMMIT), commit khi hết từ. ĐO 30/11 tự kiểm (Hà «tự làm tự kiểm đi»): lane `wayland-ptyxis` = ptyxis GTK4 thật trên gnome-shell headless Wayland riêng ⇒ `tiếng việt`; tắt ⇒ nguyên văn; engine cũ ⇒ `tieêngếng vieêtệt` (đúng lỗi Hà). Ma trận 13/13 harm 0; mã thoát ma trận nay đỏ khi lane đỏ.

CHỜ HÀ: đóng HẲN các cửa sổ ptyxis mở trước lần `ibus restart` (đo 29/11: chúng gửi 0 phím tới IBus) rồi mở lại — các phiên claude trong tmux vẫn còn.
VIỆC KẾ: (1) vim/ssh trong terminal (lane Wayland có sẵn khung); (2) `native/tests/probe_terminal_tui.py` (thăm dò 24/11, chưa commit) — quyết giữ/bỏ; (3) việc cũ: Hà gõ `ddaua`/`tieengs`/`mowis` (Files/Telegram/Firefox), dataset.
Nền: KHÔNG. Luật: nhãn `zkey`, CẤM `cd` trần; cargo `--manifest-path native/Cargo.toml`; gnome-shell riêng PHẢI có bus hệ thống giả.
