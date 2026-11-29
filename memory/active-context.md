# zkey/core — native (29/11 chiều)

ĐÃ CÀI 29/11 13:05 (Hà duyệt «Cài + bật»): engine `87e97903…` (bản forward-Backspace), `terminal_rewrite=true`, `accept-installed.sh` 5/5. Trace: `~/.local/state/zkey-native-ime/engine-trace.log`.

ĐO 29/11 14:1x (Hà gõ thật): (a) ptyxis cũ PID 4477 (từ 27/11) gửi 0 phím tới engine sau `ibus restart` ⇒ chỉ ptyxis MỚI có IME; (b) ptyxis mới: phím tới engine nhưng `ibus-gtk4` 1.5.34 BỎ mọi Backspace forward ⇒ 17 ký tự rác.
MỚI (chưa cài, chưa commit lúc ghi): terminal ⇒ **preedit** mode COMMIT, commit khi hết từ; bỏ ForwardKeyEvent + hoãn 12 ms. Ma trận 11/11, lane `launcher-tui` (`tiếng việt`, `tiền`) + đối chứng cấy ĐỎ.

VIỆC KẾ: (1) commit + đẩy; (2) cài bản preedit (`native-ime.py` = `ibus restart` ⇒ mọi ptyxis đang mở mất IME tới khi mở lại) — cần Hà duyệt lượt cài này; (3) Hà mở ptyxis MỚI gõ `tieengs vieetj` (probe `.tmp/real-terminal-typing.sh`); (4) vim/ssh; (5) việc cũ: Hà gõ `ddaua`/`tieengs`/`mowis` (Files/Telegram/Firefox), dataset.
Nền: KHÔNG. Luật: nhãn `zkey`, CẤM `cd` trần; cargo `--manifest-path native/Cargo.toml`.
