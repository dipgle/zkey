#!/bin/bash
# SPDX-License-Identifier: AGPL-3.0-or-later
# Matrix of native acceptance lanes on a private Xvfb; one fresh Xvfb per lane (xvfb-run).
# Prints one line per lane with its GATE_EXIT; harm gate (desktop document portal) around ALL lanes.
# Usage: bash scripts/accept-native-matrix.sh            (all lanes)
#        ONLY=desktop-gtk3 bash scripts/accept-native-matrix.sh   (one lane, by name)
ROOT=/mnt/data/projects/zkey
export PATH="$ROOT/.tmp/tools/root/usr/bin:$PATH"
mount_pat=" /run/user/$(id -u)/doc "
before=$(grep -c -- "$mount_pat" /proc/mounts); portal_before=$(systemctl --user is-active xdg-document-portal.service 2>/dev/null)
# Acceptance tests must not leak their throwaway XDG_*/IBUS_* environment into the user manager:
# measured 21/11 — a leaked IBUS_ADDRESS_FILE="" made ibus-daemon print
# `ibus_write_address: assertion 'pf != NULL' failed`, so the desktop's IBUS_ADDRESS file went
# stale and the input method looked broken while every gate was green.
env_snapshot() {
  systemctl --user show-environment 2>/dev/null \
    | grep -E '^(XDG_CACHE_HOME|XDG_CONFIG_HOME|XDG_DATA_HOME|IBUS_ADDRESS|IBUS_ADDRESS_FILE)=' || true
}
manager_before=$(env_snapshot)
bus_before=$(grep -h 'IBUS_DAEMON_PID' "$HOME"/.config/ibus/bus/* 2>/dev/null | head -1)
lane() {  # name, script, env assignments...
  local name="$1" script="$2"; shift 2
  [ -n "${ONLY:-}" ] && [[ "$name" != $ONLY ]] && return 0
  # -u ZKEY_MODE: a parent shell's mode must never choose what a lane measures
  # (measured 20/11: ambient ZKEY_MODE=off made a shell-plugin lane measure plain typing).
  env -u WAYLAND_DISPLAY -u DISPLAY -u XAUTHORITY -u ZKEY_MODE "$@" \
    xvfb-run -a -f "$ROOT/.tmp/xvfb-matrix.auth" -s "-screen 0 1280x800x24 -nolisten tcp" \
    bash -c 'export ZKEY_TEST_DISPLAY="$DISPLAY"; cd '"$ROOT"' && /usr/bin/python3 '"$script" \
    > "$ROOT/.tmp/matrix-$name.log" 2>&1
  local code=$?
  echo "LANE $name exit=$code  $(grep -E '^PASS|FAILED|NOT_MEASURABLE' "$ROOT/.tmp/matrix-$name.log" | head -2 | cut -c1-200 | tr '\n' '|')"
  # Blind spot fixed 30/11: the matrix exit used to reflect ONLY the harm gate, so a red
  # lane still ended in exit 0. Red (any code but 0/2) beats not-measurable (2).
  lanes=$((lanes + 1))
  if [ "$code" = 2 ]; then unmeasured=$((unmeasured + 1)); elif [ "$code" != 0 ]; then red=$((red + 1)); fi
}
lanes=0 red=0 unmeasured=0
lane launcher         native/tests/accept_launcher.py
lane launcher-vte     native/tests/accept_launcher.py  ZKEY_NATIVE_VTE=1
lane launcher-health  native/tests/accept_launcher.py  ZKEY_NATIVE_HEALTH_FAULT=1
# Terminal TUI (`cat` in VTE, no shell plugin): switch on ⇒ "tiếng"; switch off ⇒ raw (reverse control).
lane launcher-tui     native/tests/accept_launcher.py  ZKEY_NATIVE_TUI=1 ZKEY_NATIVE_TERMINAL_REWRITE=1
lane launcher-tui-off native/tests/accept_launcher.py  ZKEY_NATIVE_TUI=1 ZKEY_NATIVE_TERMINAL_REWRITE=0
lane desktop-gtk3     native/tests/accept_desktop.py
lane desktop-gtk4     native/tests/accept_desktop.py   ZKEY_NATIVE_GTK4=1
lane desktop-settings native/tests/accept_desktop.py   ZKEY_NATIVE_SETTINGS=1
# PRODUCTION path: the ibus-daemon starts `zkey-native --ibus` from a component XML.
lane component-gtk3   native/tests/accept_desktop.py   ZKEY_NATIVE_COMPONENT_MODE=1
lane component-gtk4   native/tests/accept_desktop.py   ZKEY_NATIVE_COMPONENT_MODE=1 ZKEY_NATIVE_GTK4=1
# N05 (toolkit level): key → GtkEntry text, xkb vs zkey, with a harness-injected slow arm.
lane latency          native/tests/accept_latency.py
# Hà's real terminal path: ptyxis (GTK4 VTE) on a private headless WAYLAND GNOME Shell,
# GTK_IM_MODULE=ibus, keys via Mutter RemoteDesktop. The forward-Backspace engine
# (310ab14) is red here exactly as on Hà's desktop: 'tieêngếng vieêtệt'.
lane wayland-ptyxis     native/tests/accept_wayland_ptyxis.py ZKEY_NATIVE_TERMINAL_REWRITE=1
lane wayland-ptyxis-off native/tests/accept_wayland_ptyxis.py ZKEY_NATIVE_TERMINAL_REWRITE=0
# Full-screen TUI: vi in that ptyxis — insert, Esc, :wq. An engine that swallows Esc is red.
lane wayland-vi         native/tests/accept_wayland_ptyxis.py ZKEY_NATIVE_TERMINAL_REWRITE=1 ZKEY_WL_TUI=vi
# Raw-mode program (like claude/Ink), no Enter: the text must arrive while typing.
# The preedit engine (35ee29a) is red here: 'tiếng ' — the word being typed never arrives.
lane wayland-raw        native/tests/accept_wayland_ptyxis.py ZKEY_NATIVE_TERMINAL_REWRITE=1 ZKEY_WL_TUI=raw
# Hà's layout: that raw program inside tmux inside ptyxis.
lane wayland-tmux       native/tests/accept_wayland_ptyxis.py ZKEY_NATIVE_TERMINAL_REWRITE=1 ZKEY_WL_TUI=tmux-raw
# Machine-speed typing stays literal with the switch on (per-word burst rule; red without it).
lane wayland-burst      native/tests/accept_wayland_ptyxis.py ZKEY_NATIVE_TERMINAL_REWRITE=1 ZKEY_WL_BURST=1
# Deliberate leak used to prove the harm gate above CAN go red (run on demand, cleans up after).
if [ "${ONLY:-}" = self-test-leak ]; then
  systemctl --user set-environment XDG_CACHE_HOME=/tmp/zkey-gate-probe
  echo "LANE self-test-leak exit=0  (deliberately set XDG_CACHE_HOME in the user manager)"
fi
after=$(grep -c -- "$mount_pat" /proc/mounts); portal_after=$(systemctl --user is-active xdg-document-portal.service 2>/dev/null)
manager_after=$(env_snapshot)
bus_after=$(grep -h 'IBUS_DAEMON_PID' "$HOME"/.config/ibus/bus/* 2>/dev/null | head -1)
echo "HARM_GATE portal $portal_before->$portal_after mount $before->$after"
harm=0
if [ "$manager_before" != "$manager_after" ]; then
  echo "ẢNH HƯỞNG MÁY: bộ kiểm đổi env của user manager (XDG_*/IBUS_*)"
  echo "  trước: $manager_before"
  echo "  sau:   $manager_after"
  harm=1
fi
if [ "$bus_before" != "$bus_after" ]; then
  echo "ẢNH HƯỞNG MÁY: IBUS_DAEMON_PID trong ~/.config/ibus/bus đổi ($bus_before -> $bus_after)"
  harm=1
fi
[ "$harm" = 0 ] && echo "MÁY NGUYÊN: env user manager và IBUS_DAEMON_PID không đổi"
if [ "${ONLY:-}" = self-test-leak ]; then
  # The leak was the point of the lane: put the machine back exactly as it was.
  systemctl --user unset-environment XDG_CACHE_HOME
  echo "self-test-leak: XDG_CACHE_HOME removed again; gate must have been red"
fi
echo "MATRIX_DONE harm=$harm lanes=$lanes red=$red not_measurable=$unmeasured"
[ "$harm" = 0 ] || exit 1
[ "$red" = 0 ] || exit 1
[ "$unmeasured" = 0 ] || exit 2
[ "$lanes" -gt 0 ] || exit 2  # ONLY= matched nothing: nothing was measured
