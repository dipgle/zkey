# zkey/core — native (29/11)

ĐÃ CÀI trước đó (engine `0db0b4dd…`, 23/11): bộ đệm từ đầu tiên · terminal `sawc` · phím hình muộn `ddaua→đâu` · cổng AT-SPI exit 2.

ĐÃ CÀI 29/11 (Hà duyệt «Cài + bật»): engine `87e97903…` (cài = build, PID 3966562), `native-ime.py disable`→`enable --trace` mã 0/0, `--set terminal_rewrite=true`, `accept-installed.sh` 5/5 GATE 0. Trace: `~/.local/state/zkey-native-ime/engine-trace.log`.
MỚI 29/11: **công tắc `terminal_rewrite`** (Hà 24/11 «chỉnh cho terminal đi») — engine ghép trong terminal/TUI bằng Backspace forward + commit hoãn 12 ms; mặc định TẮT; `--set` báo rủi ro mật khẩu; plugin bash nhường khi BẬT.
- Gốc lỗi bản dở 24/11: `ForwardKeyEvent` thiếu tham số `state` ⇒ ibus-daemon bỏ ⇒ `tieêngếng`. Sửa ⇒ lane `launcher-tui` `tiếng`, `launcher-tui-off` nguyên văn.
- Đo: Rust 74+8+5+2 · clippy/fmt 0 · Python 90 · ma trận 11/11 harm=0 · tmux GATE 0.

CHƯA ĐO: ptyxis (GTK4 VTE — thiếu typelib Vte-3.91), vim/ssh; Hà gõ thật; hoãn 12 ms dưới tải.
VIỆC KẾ: (1) cài engine mới (`native-ime.py`) + `accept-installed.sh`; (2) Hà `zkey-native --set terminal_rewrite=true` rồi gõ trong ptyxis/vim; (3) thay hoãn-theo-giờ bằng xác nhận nếu đo được đảo thứ tự; (4) việc cũ: Hà gõ `ddaua`/`tieengs`/`mowis` (Files/Telegram/Firefox), dataset.
Nền: KHÔNG. Luật: nhãn `zkey`, CẤM `cd` trần; cargo `--manifest-path native/Cargo.toml`.
