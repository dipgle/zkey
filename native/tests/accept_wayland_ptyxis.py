#!/usr/bin/python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Hà's real terminal path, reproduced privately: ptyxis (GTK4 VTE) on a WAYLAND
GNOME Shell with GTK_IM_MODULE=ibus, typing through the native engine.

Why: on Hà's desktop (29/11) ibus-gtk4 dropped every forwarded BackSpace into
VTE-GTK4 — the Xvfb lanes only cover GTK3 VTE. Here, inside
`zkey-native --experimental-rewrite --run` (own session bus, own IBus, own engine),
this script starts `gnome-shell --headless --wayland` on a virtual monitor, opens
ptyxis running `cat > OUT` (no shell, no plugin: only the engine can compose), and
types real keys through Mutter's RemoteDesktop API on that PRIVATE bus. Nothing on
Hà's desktop is touched. Verdict = bytes `cat` received.
  ZKEY_NATIVE_TERMINAL_REWRITE=1  ⇒ expect "tiếng việt"
  otherwise                       ⇒ expect "tieengs vieetj" (reverse control)
Exit 0 pass · 1 wrong text · 2 not measurable. Synthetic words only; nothing logged.
"""
from pathlib import Path
import os
import signal
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[2]
WORDS = "tieengs vieetj"
# Linux evdev codes (input-event-codes.h) for the synthetic words, US layout.
EVDEV = {"t": 20, "i": 23, "e": 18, "n": 49, "g": 34, "s": 31, "v": 47, "j": 36,
         " ": 57, "\n": 28, "\b": 14, "w": 17, "q": 16, "\x1b": 1, ";": 39}
SHIFTED = {":": ";"}
# ZKEY_WL_TUI=vi: a real full-screen TUI. Insert the words, then Esc :wq — Esc must
# reach vi (leave insert mode) and the finished word must already be in the buffer.
VI_KEYS = "i" + WORDS + "\x1b:wq\n"
# ZKEY_WL_BURST=1: machine-speed typing (no pause between keys) must stay literal even
# with the switch on (15/11: `git reset` -> `git rết`). The first word starts after a
# pause, as a script typing into a terminal would; the Telex word after it is a burst.
BURST = "ls tieengs"
EVDEV["l"] = 38


def outside():
    binary = Path(os.environ.get("ZKEY_NATIVE_BINARY", ROOT / "native/target/release/zkey-native"))
    for tool in (binary, Path("/usr/bin/gnome-shell"), Path("/usr/bin/ptyxis")):
        if not tool.exists():
            print(f"NOT_MEASURABLE: {tool} missing")
            return 2
    rewrite = os.environ.get("ZKEY_NATIVE_TERMINAL_REWRITE") == "1"
    with tempfile.TemporaryDirectory(prefix="wl-config-", dir=ROOT / ".tmp") as temporary:
        base = Path(temporary)
        for name in ("config", "cache", "data"):
            (base / name).mkdir(mode=0o700)
        out = base / "cat-out.txt"
        out.write_text("")
        config = base / "preferences.toml"
        config.write_text(
            "schema = 1\nenabled = true\ntone_style = \"modern\"\nmax_word_keys = 256\n"
            f"experimental_rewrite = true\nwebkit_compat = false\nterminal_rewrite = {'true' if rewrite else 'false'}\n"
            "generation = \"initial\"\n")
        env = dict(os.environ, XDG_RUNTIME_DIR=str(ROOT / ".tmp"), XDG_CONFIG_HOME=str(base / "config"),
                   XDG_CACHE_HOME=str(base / "cache"), XDG_DATA_HOME=str(base / "data"),
                   ZKEY_NATIVE_CONFIG_PATH=str(config), ZKEY_NATIVE_TRACE="1")
        for name in ("WAYLAND_DISPLAY", "DISPLAY", "IBUS_ADDRESS", "DBUS_SESSION_BUS_ADDRESS"):
            env.pop(name, None)
        log = (ROOT / ".tmp/wayland-ptyxis.log").open("w")
        result = subprocess.run(
            [str(binary), "--experimental-rewrite", "--run", sys.executable, str(Path(__file__).resolve()),
             "--inside", str(out), "1" if rewrite else "0"],
            env=env, stdout=log, stderr=subprocess.STDOUT, timeout=120, start_new_session=True)
        log.close()
        verdict = [line for line in (ROOT / ".tmp/wayland-ptyxis.log").read_text(errors="replace").splitlines()
                   if line.startswith(("PASS", "WAYLAND PTYXIS FAILED", "NOT_MEASURABLE"))]
        print("\n".join(verdict) or f"NOT_MEASURABLE: launcher exited {result.returncode} without a verdict")
        if not verdict:
            return 2
        return 0 if verdict[-1].startswith("PASS") else 1 if verdict[-1].startswith("WAYLAND") else 2


def inside(out, rewrite):
    import gi
    gi.require_version("Gio", "2.0")
    from gi.repository import Gio, GLib

    root = Path(os.environ["ZKEY_NATIVE_SESSION_ROOT"])
    runtime = Path(os.environ["XDG_RUNTIME_DIR"])
    bus = Gio.bus_get_sync(Gio.BusType.SESSION, None)

    def call(name, path, interface, method, args=None, reply=None):
        return bus.call_sync(name, path, interface, method, args,
                             GLib.VariantType(reply) if reply else None, 0, 5000, None)

    def owned(name):
        return call("org.freedesktop.DBus", "/org/freedesktop/DBus", "org.freedesktop.DBus",
                    "NameHasOwner", GLib.Variant("(s)", (name,)), "(b)")[0]

    # ISOLATION (measured 30/11, first run): on the real system bus this shell asked
    # logind for "the" session, found Hà's (session 2) and registered it with GDM.
    # It gets an EMPTY private bus as its system bus instead: no logind, no GDM, no NM.
    system_socket = runtime / "system-bus"
    system_bus = subprocess.Popen(
        ["dbus-daemon", "--session", "--nofork", "--nopidfile", f"--address=unix:path={system_socket}"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    deadline = time.monotonic() + 5
    while time.monotonic() < deadline and not system_socket.exists():
        time.sleep(0.05)
    if not system_socket.exists():
        os.killpg(system_bus.pid, signal.SIGTERM)
        print("NOT_MEASURABLE: private stand-in system bus did not start")
        return 2
    isolated = {"DBUS_SYSTEM_BUS_ADDRESS": f"unix:path={system_socket}"}
    # Hà's input source, in a PRIVATE keyfile (never dconf): with the in-memory default
    # (no sources) the shell switches IBus to plain xkb at startup and disables zkey.
    keyfile = Path(os.environ["XDG_CONFIG_HOME"]) / "glib-2.0/settings/keyfile"
    keyfile.parent.mkdir(parents=True, exist_ok=True)
    keyfile.write_text("[org/gnome/desktop/input-sources]\nsources=[('ibus', 'zkey-native')]\n"
                       "mru-sources=[('ibus', 'zkey-native')]\n")
    shell_env = dict(os.environ, XDG_SESSION_TYPE="wayland", XDG_CURRENT_DESKTOP="GNOME",
                     GSETTINGS_BACKEND="keyfile", **isolated)
    for name in ("DISPLAY", "WAYLAND_DISPLAY", "XDG_SESSION_ID"):
        shell_env.pop(name, None)
    shell_log = (ROOT / ".tmp/wayland-shell.log").open("w")
    shell = subprocess.Popen(
        ["gnome-shell", "--headless", "--wayland", "--no-x11", "--virtual-monitor", "1024x768",
         "--wayland-display", "zkey-wl"],
        env=shell_env, stdout=shell_log, stderr=subprocess.STDOUT, start_new_session=True)
    ptyxis = None
    try:
        deadline = time.monotonic() + 40
        while time.monotonic() < deadline and not (
                (runtime / "zkey-wl").exists() and owned("org.gnome.Mutter.RemoteDesktop")
                and owned("org.gnome.Shell")):
            if shell.poll() is not None:
                print(f"NOT_MEASURABLE: gnome-shell exited {shell.returncode} (see .tmp/wayland-shell.log)")
                return 2
            time.sleep(0.2)
        if shell.poll() is not None or not (runtime / "zkey-wl").exists():
            print("NOT_MEASURABLE: headless gnome-shell never offered a Wayland socket and RemoteDesktop")
            return 2
        # GNOME Shell opens with the overview. Leave it BEFORE the window maps, so the
        # window is activated like any newly opened app (keys must not hit the search).
        deadline = time.monotonic() + 30
        while True:  # the bus name appears before the shell exports /org/gnome/Shell
            try:
                call("org.gnome.Shell", "/org/gnome/Shell", "org.freedesktop.DBus.Properties", "Set",
                     GLib.Variant("(ssv)", ("org.gnome.Shell", "OverviewActive", GLib.Variant("b", False))))
                break
            except GLib.Error:
                if time.monotonic() > deadline or shell.poll() is not None:
                    raise
                time.sleep(0.3)
        time.sleep(1.0)
        app_env = dict(os.environ, WAYLAND_DISPLAY="zkey-wl", GDK_BACKEND="wayland", GTK_IM_MODULE="ibus",
                       IBUS_ENABLE_SYNC_MODE="1", **isolated,
                       # DECLARED SHORTCUT (as accept_ptyxis_native.py): the shim makes ptyxis
                       # spawn `cat` itself; the private runtime has no user manager. IME untouched.
                       PATH=f"{ROOT / 'native/tests/shim'}:{os.environ.get('PATH', '')}")
        app_env.pop("DISPLAY", None)
        if os.environ.get("ZKEY_WL_IM"):  # diagnosis: "wayland" = text-input via gnome-shell
            app_env["GTK_IM_MODULE"] = os.environ["ZKEY_WL_IM"]
        if os.environ.get("ZKEY_WL_DEBUG") == "1":  # diagnosis only: which IM module GTK picks
            app_env.update(GTK_DEBUG="modules", G_MESSAGES_DEBUG="all")
        probe = os.environ.get("ZKEY_WL_APP")  # diagnosis: "entry" / "entry-terminal"
        tui = os.environ.get("ZKEY_WL_TUI") == "vi"
        # ZKEY_WL_TUI=raw: a raw-mode program (like claude/Ink) that records every byte
        # the moment it arrives — the text must reach it while the person types, with
        # no Enter (Hà 03/12: a preedit-only word never reached claude).
        raw = os.environ.get("ZKEY_WL_TUI") in ("raw", "tmux-raw")
        inner = (f"exec vi -u NONE -i NONE -N '{out}'" if tui else
                 f"stty raw -echo; exec cat > '{out}'" if raw else f"exec cat > '{out}'")
        if os.environ.get("ZKEY_WL_TUI") == "tmux-raw":
            # Hà's layout: the program runs in tmux inside ptyxis (private tmux server).
            app_env["TMUX_TMPDIR"] = str(runtime)
            app_env.pop("TMUX", None)
            inner = f"exec tmux -L zkeytest -f /dev/null new-session \\\"stty raw -echo; exec cat > {out}\\\""
        command = ([sys.executable, str(ROOT / "native/tests/wayland_entry_app.py"), str(out),
                    "terminal" if probe == "entry-terminal" else "free"] if probe else
                   ["ptyxis", "--standalone", "-x", f"/bin/bash --norc --noprofile -c \"{inner}\""])
        if os.environ.get("ZKEY_WL_STRACE") == "1":  # diagnosis: which IBus calls the app sends
            command = ["strace", "-f", "-qq", "-e", "trace=sendmsg,writev,write", "-s", "160",
                       "-o", str(ROOT / ".tmp/wayland-app.strace")] + command
        ptyxis = subprocess.Popen(command, env=app_env, stdout=shell_log, stderr=subprocess.STDOUT,
                                  start_new_session=True)
        def writes_out(pid):
            try:
                return os.readlink(f"/proc/{pid}/fd/1") == str(out)
            except OSError:
                return False
        deadline = time.monotonic() + 25
        def edits_out(pid):
            try:
                return str(out).encode() in Path(f"/proc/{pid}/cmdline").read_bytes()
            except OSError:
                return False
        started = edits_out if tui else writes_out
        while not probe and time.monotonic() < deadline:
            # After `exec`, the command line is just `cat`: find it by its stdout.
            if any(started(pid) for pid in os.listdir("/proc") if pid.isdigit()):
                break
            time.sleep(0.2)
        if not probe and time.monotonic() >= deadline:
            print(f"NOT_MEASURABLE: ptyxis never started {'vi' if tui else 'cat'}")
            return 2
        time.sleep(2.5)
        # The startup animation may bring the overview back after the first request:
        # leave it again with the window mapped, and confirm it is really gone.
        properties = "org.freedesktop.DBus.Properties"
        call("org.gnome.Shell", "/org/gnome/Shell", properties, "Set",
             GLib.Variant("(ssv)", ("org.gnome.Shell", "OverviewActive", GLib.Variant("b", False))))
        time.sleep(1.0)
        overview = call("org.gnome.Shell", "/org/gnome/Shell", properties, "Get",
                        GLib.Variant("(ss)", ("org.gnome.Shell", "OverviewActive")), "(v)")[0]
        if overview:
            print("NOT_MEASURABLE: the overview is still active; keys would go to its search")
            return 2
        session = call("org.gnome.Mutter.RemoteDesktop", "/org/gnome/Mutter/RemoteDesktop",
                       "org.gnome.Mutter.RemoteDesktop", "CreateSession", None, "(o)")[0]
        remote = "org.gnome.Mutter.RemoteDesktop.Session"
        call("org.gnome.Mutter.RemoteDesktop", session, remote, "Start")
        time.sleep(0.5)
        # Measured 30/11: the first key after Start is swallowed (13 of 14 raw characters
        # arrived, with or without the engine). A lone Shift tap primes the virtual
        # keyboard; the engine passes modifiers through untouched.
        for pressed in (True, False):
            call("org.gnome.Mutter.RemoteDesktop", session, remote, "NotifyKeyboardKeycode",
                 GLib.Variant("(ub)", (42, pressed)))  # KEY_LEFTSHIFT
            time.sleep(0.05)
        time.sleep(0.3)
        def key(code, pressed):  # evdev keycodes, like a physical keyboard
            call("org.gnome.Mutter.RemoteDesktop", session, remote, "NotifyKeyboardKeycode",
                 GLib.Variant("(ub)", (code, pressed)))
        burst = os.environ.get("ZKEY_WL_BURST") == "1"
        for char in VI_KEYS if tui else WORDS if raw else (BURST if burst else WORDS) + "\n":
            shifted = char in SHIFTED
            if shifted:
                key(42, True)
            for pressed in (True, False):
                key(EVDEV[SHIFTED.get(char, char)], pressed)
            if shifted:
                key(42, False)
            if not burst:
                time.sleep(0.04)  # human pace: above the engine's 8 ms machine gate
        if raw:
            time.sleep(1.5)  # no Enter: whatever arrived by now is what the program has
            shown = []
            for char in Path(out).read_text(errors="replace"):
                if char == "\x7f":  # the program's own Backspace handling
                    if shown:
                        shown.pop()
                else:
                    shown.append(char)
            got = "".join(shown)
        else:
            until = time.monotonic() + 4
            while time.monotonic() < until and "\n" not in Path(out).read_text():
                time.sleep(0.1)
            got = Path(out).read_text().rstrip("\n")
        call("org.gnome.Mutter.RemoteDesktop", session, remote, "Stop")
        # Is ptyxis even a client of this IBus? Match its socket inodes to the daemon's peers.
        ibus_path = os.environ.get("IBUS_ADDRESS", "").removeprefix("unix:path=").split(",")[0]
        table = subprocess.run(["ss", "-xpn"], capture_output=True, text=True).stdout.splitlines()
        peers = {line.split()[7] for line in table if len(line.split()) > 7 and line.split()[4] == ibus_path}
        mine = {line.split()[5] for line in table if f"pid={ptyxis.pid}," in line}
        print(f"DIAG ptyxis_ibus_connections={len(peers & mine)}")
    except GLib.Error as error:
        # D-Bus error texts name methods/objects, never typed text.
        print(f"NOT_MEASURABLE: D-Bus on the private bus failed ({error.domain} {error.code}: {error.message})")
        return 2
    finally:
        if os.environ.get("ZKEY_WL_TUI") == "tmux-raw":
            # The tmux server daemonizes out of ptyxis's process group: stop it by name.
            subprocess.run(["tmux", "-L", "zkeytest", "kill-server"], env=dict(os.environ, TMUX_TMPDIR=str(runtime)),
                           capture_output=True, timeout=10)
        for process in (ptyxis, shell, system_bus):
            if process is not None and process.poll() is None:
                os.killpg(process.pid, signal.SIGTERM)
                try:
                    process.wait(timeout=8)
                except subprocess.TimeoutExpired:
                    os.killpg(process.pid, signal.SIGKILL)
        shell_log.close()
    engine = (root / "engine.log").read_text(errors="replace") if (root / "engine.log").exists() else ""
    keys, terminal = engine.count("call ProcessKeyEvent"), engine.count("content-type purpose=10")
    print(f"DIAG ProcessKeyEvent={keys} terminal_contexts={terminal} cat_chars={len(got)}")
    if keys == 0 or terminal == 0:
        print(f"NOT_MEASURABLE: engine saw keys={keys} terminal_contexts={terminal}; keys did not pass through IBus")
        return 2
    expect = (BURST if os.environ.get("ZKEY_WL_BURST") == "1"
              else "tiếng việt" if rewrite else WORDS)
    if got != expect:
        print(f"WAYLAND PTYXIS FAILED: terminal_rewrite={rewrite} cat received {got!r}, expected {expect!r}")
        return 1
    print(f"PASS wayland ptyxis (GTK4 VTE, GTK_IM_MODULE=ibus): terminal_rewrite={rewrite} cat received {got!r}")
    return 0


if __name__ == "__main__":
    try:
        if sys.argv[1:2] == ["--inside"]:
            status = inside(sys.argv[2], sys.argv[3] == "1")
        else:
            status = outside()
    except (OSError, RuntimeError, subprocess.TimeoutExpired) as error:
        print(f"NOT_MEASURABLE: {type(error).__name__}")
        status = 2
    print(f"GATE_EXIT={status}", flush=True)
    raise SystemExit(status)
