#!/usr/bin/python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Diagnosis app for accept_wayland_ptyxis.py (ZKEY_WL_APP=entry): one GTK4 entry,
input purpose given by argv[2] ("terminal" or "free"); Enter writes its text to
argv[1]. Separates "harness keys bypass IBus" from "VTE bypasses IBus"."""
import sys

import gi

gi.require_version("Gtk", "4.0")
from gi.repository import Gtk  # noqa: E402

OUT, PURPOSE = sys.argv[1], sys.argv[2]


def activate(app):
    window = Gtk.ApplicationWindow(application=app, title="zkey wayland entry")
    entry = Gtk.Entry()
    if PURPOSE == "terminal":
        entry.set_input_purpose(Gtk.InputPurpose.TERMINAL)

    def done(widget):
        # Booleans only (no text): GTK focuses an input method only in an active window.
        probe = Gtk.IMMulticontext()
        probe.set_client_widget(widget)
        probe.focus_in()
        print(f"DIAG entry window_active={window.is_active()} entry_focus={widget.has_focus()} "
              f"text_focus={widget.get_delegate().has_focus()} im_module={probe.get_context_id()}", flush=True)
        probe.focus_out()
        probe.set_client_widget(None)
        with open(OUT, "w", encoding="utf-8") as handle:
            handle.write(widget.get_text() + "\n")
    entry.connect("activate", done)
    window.set_child(entry)
    window.set_default_size(600, 120)
    window.present()
    entry.grab_focus()


app = Gtk.Application(application_id="org.zkey.WaylandEntryProbe")
app.connect("activate", activate)
app.run([])
