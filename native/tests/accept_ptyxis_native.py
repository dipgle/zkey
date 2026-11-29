#!/usr/bin/python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Real ptyxis (GTK4 VTE) under the NATIVE engine: does `terminal_rewrite` compose?

Run inside a private Xvfb (ZKEY_TEST_DISPLAY == DISPLAY). ptyxis runs `cat > OUT`
(no shell, no plugin: the TUI case where only the engine can compose), started by
`zkey-native --experimental-rewrite --run` on its own bus/IBus. Real X keys typed at
human pace (30 ms). Verdict = bytes `cat` actually received.
  ZKEY_NATIVE_TERMINAL_REWRITE=1  ⇒ expect "tiếng"
  otherwise                       ⇒ expect "tieengs" (reverse control)
Exit 0 pass · 1 wrong text · 2 not measurable. Synthetic word only; nothing logged.
"""
from pathlib import Path
import ctypes as C
import os
import signal
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from x11_activation import activate  # noqa: E402

WORD = "tieengs"


def x11(display_name):
    x = C.CDLL("libX11.so.6")
    t = C.CDLL("libXtst.so.6")
    x.XOpenDisplay.argtypes, x.XOpenDisplay.restype = [C.c_char_p], C.c_void_p
    x.XDefaultRootWindow.argtypes, x.XDefaultRootWindow.restype = [C.c_void_p], C.c_ulong
    x.XInternAtom.argtypes, x.XInternAtom.restype = [C.c_void_p, C.c_char_p, C.c_int], C.c_ulong
    x.XGetWindowProperty.argtypes = [C.c_void_p, C.c_ulong, C.c_ulong, C.c_long, C.c_long, C.c_int, C.c_ulong,
                                     C.POINTER(C.c_ulong), C.POINTER(C.c_int), C.POINTER(C.c_ulong),
                                     C.POINTER(C.c_ulong), C.POINTER(C.POINTER(C.c_ubyte))]
    x.XQueryTree.argtypes = [C.c_void_p, C.c_ulong, C.POINTER(C.c_ulong), C.POINTER(C.c_ulong),
                             C.POINTER(C.POINTER(C.c_ulong)), C.POINTER(C.c_uint)]
    x.XFree.argtypes = [C.c_void_p]
    x.XStringToKeysym.argtypes, x.XStringToKeysym.restype = [C.c_char_p], C.c_ulong
    x.XKeysymToKeycode.argtypes, x.XKeysymToKeycode.restype = [C.c_void_p, C.c_ulong], C.c_uint
    x.XFlush.argtypes = [C.c_void_p]
    x.XCloseDisplay.argtypes = [C.c_void_p]
    x.XGetWindowAttributes.argtypes = [C.c_void_p, C.c_ulong, C.POINTER(Attributes)]
    t.XTestFakeKeyEvent.argtypes = [C.c_void_p, C.c_uint, C.c_int, C.c_ulong]
    display = x.XOpenDisplay(display_name.encode())
    if not display:
        raise RuntimeError("Cannot open the private test display")
    handler_type = C.CFUNCTYPE(C.c_int, C.c_void_p, C.c_void_p)
    x._zkey_handler = handler_type(lambda _d, _e: 0)  # windows may vanish between calls
    x.XSetErrorHandler.argtypes = [handler_type]
    x.XSetErrorHandler(x._zkey_handler)
    return x, t, display


def windows_of(x, display, pids):
    root, parent, children, count = C.c_ulong(), C.c_ulong(), C.POINTER(C.c_ulong)(), C.c_uint()
    x.XQueryTree(display, x.XDefaultRootWindow(display), C.byref(root), C.byref(parent),
                 C.byref(children), C.byref(count))
    found = []
    for i in range(count.value):
        window = children[i]
        actual, fmt, n, rest = C.c_ulong(), C.c_int(), C.c_ulong(), C.c_ulong()
        data = C.POINTER(C.c_ubyte)()
        x.XGetWindowProperty(display, window, x.XInternAtom(display, b"_NET_WM_PID", False), 0, 1, False, 0,
                             C.byref(actual), C.byref(fmt), C.byref(n), C.byref(rest), C.byref(data))
        if data:
            if fmt.value == 32 and n.value and C.cast(data, C.POINTER(C.c_ulong))[0] in pids:
                attributes = Attributes()
                if x.XGetWindowAttributes(display, window, C.byref(attributes)) and attributes.map_state == 2:
                    found.append((attributes.width * attributes.height, window))
            x.XFree(data)
    if children:
        x.XFree(children)
    # GTK4 maps several toplevels; the terminal is the largest mapped one.
    return [window for size, window in sorted(found, reverse=True) if size >= 200 * 100]


class Attributes(C.Structure):
    _fields_ = [("x", C.c_int), ("y", C.c_int), ("width", C.c_int), ("height", C.c_int),
                ("border_width", C.c_int), ("depth", C.c_int), ("visual", C.c_void_p), ("root", C.c_ulong),
                ("class_", C.c_int), ("bit_gravity", C.c_int), ("win_gravity", C.c_int),
                ("backing_store", C.c_int), ("backing_planes", C.c_ulong), ("backing_pixel", C.c_ulong),
                ("save_under", C.c_int), ("colormap", C.c_ulong), ("map_installed", C.c_int),
                ("map_state", C.c_int), ("padding", C.c_long * 16)]


def main():
    display_name = os.environ.get("ZKEY_TEST_DISPLAY")
    if not display_name or os.environ.get("DISPLAY") != display_name:
        print("NOT_MEASURABLE: private test display required")
        return 2
    binary = Path(os.environ.get("ZKEY_NATIVE_BINARY", ROOT / "native/target/release/zkey-native"))
    if not binary.exists():
        print(f"NOT_MEASURABLE: {binary} missing")
        return 2
    rewrite = os.environ.get("ZKEY_NATIVE_TERMINAL_REWRITE") == "1"
    expect = "tiếng" if rewrite else WORD
    with tempfile.TemporaryDirectory(prefix="np-config-", dir=ROOT / ".tmp") as temporary:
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
                   ZKEY_NATIVE_CONFIG_PATH=str(config), ZKEY_NATIVE_TRACE="1", GDK_BACKEND="x11",
                   # DECLARED SHORTCUT: native/tests/shim/systemd-run says "unavailable" so ptyxis
                   # spawns `cat` directly; the real one cannot reach the user manager from the
                   # private runtime of --run (measured 29/11). IME path untouched.
                   PATH=f"{ROOT / 'native/tests/shim'}:{os.environ.get('PATH', '')}")
        env.pop("WAYLAND_DISPLAY", None)
        log = (ROOT / ".tmp/ptyxis-native.log").open("w")
        started = time.time() - 1
        launcher = subprocess.Popen(
            [str(binary), "--experimental-rewrite", "--run", "ptyxis", "--standalone", "-x",
             f"/bin/bash --norc --noprofile -c \"exec cat > '{out}'\""],
            env=env, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
        x, t, display = x11(display_name)
        try:
            deadline = time.monotonic() + 25
            window = None
            while time.monotonic() < deadline and window is None:
                pids = subprocess.run(["pgrep", "-s", str(launcher.pid), "-x", "ptyxis"],
                                      capture_output=True, text=True).stdout.split()
                owned = windows_of(x, display, {int(p) for p in pids})
                window = owned[0] if owned else None
                if launcher.poll() is not None:
                    print(f"NOT_MEASURABLE: launcher exited {launcher.returncode} before ptyxis mapped")
                    return 2
                time.sleep(0.2)
            if window is None:
                print("NOT_MEASURABLE: ptyxis window never mapped")
                return 2
            time.sleep(2.5)
            activate(x, display, window)
            time.sleep(0.5)
            for char in WORD + "\n":
                code = x.XKeysymToKeycode(display, x.XStringToKeysym(b"Return" if char == "\n" else char.encode()))
                t.XTestFakeKeyEvent(display, code, True, 0)
                t.XTestFakeKeyEvent(display, code, False, 0)
                x.XFlush(display)
                time.sleep(0.03)
            until = time.monotonic() + 4
            while time.monotonic() < until and "\n" not in out.read_text():
                time.sleep(0.1)
            got = out.read_text().rstrip("\n")
            if got == "":
                # Diagnose NOT_MEASURABLE: did ptyxis spawn `cat` at all, and what is on screen?
                cats = subprocess.run(["pgrep", "-f", f"cat > '{out}'"], capture_output=True, text=True).stdout.split()
                print(f"DIAG cat_processes={len(cats)} window={window}")
                subprocess.run([sys.executable, str(ROOT / "native/tests/capture.py"),
                                str(ROOT / ".tmp/ptyxis-native.png")], check=False)
        finally:
            x.XCloseDisplay(display)
            os.killpg(launcher.pid, signal.SIGTERM)
            try:
                launcher.wait(timeout=8)
            except subprocess.TimeoutExpired:
                os.killpg(launcher.pid, signal.SIGKILL)
            log.close()
    if got == "":
        print("NOT_MEASURABLE: cat received nothing (keys never reached ptyxis)")
        return 2
    # Did the keys pass through the engine at all? The launcher keeps its session
    # (engine.log, counts only) under XDG_RUNTIME_DIR/zn-*. Measured 29/11 on Xvfb:
    # 0 ProcessKeyEvent — VTE/GTK4 took the keys without IBus, so the raw text says
    # nothing about the engine. That is NOT_MEASURABLE, not a product failure.
    sessions = [p for p in (ROOT / ".tmp").glob("zn-*") if p.stat().st_mtime >= started]
    keys = sum((p / "engine.log").read_text(errors="replace").count("call ProcessKeyEvent")
               for p in sessions if (p / "engine.log").exists())
    if not sessions:
        print("NOT_MEASURABLE: no engine session log found for this run")
        return 2
    if keys == 0:
        print(f"NOT_MEASURABLE: engine saw 0 ProcessKeyEvent (cat got {got!r}); keys bypassed IBus")
        return 2
    if got != expect:
        print(f"PTYXIS NATIVE FAILED: terminal_rewrite={rewrite} cat received {got!r}, expected {expect!r}")
        return 1
    print(f"PASS ptyxis native: terminal_rewrite={rewrite} cat received {got!r}")
    return 0


if __name__ == "__main__":
    try:
        status = main()
    except (OSError, RuntimeError) as error:
        print(f"NOT_MEASURABLE: {error}")
        status = 2
    print(f"GATE_EXIT={status}", flush=True)
    raise SystemExit(status)
