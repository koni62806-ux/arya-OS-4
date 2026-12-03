#!/usr/bin/env python3
"""Lightweight GTK3 Arya dock for XFCE; an early functional prototype."""
import os
import shutil
import subprocess
from pathlib import Path
from urllib.parse import quote_plus

import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, Gdk

CSS = b"""
window { background: transparent; }
.dock { background: rgba(25, 27, 43, 0.94); border: 1px solid rgba(255,255,255,0.18); border-radius: 20px; padding: 8px; }
button { color: #f5f4ff; background: rgba(255,255,255,0.08); border: 0; border-radius: 13px; padding: 9px; }
button:hover { background: rgba(160,145,255,0.28); }
"""

class AryaDock(Gtk.Window):
    def __init__(self):
        super().__init__(title="Arya Dock")
        self.set_decorated(False)
        self.set_keep_above(True)
        self.set_type_hint(Gdk.WindowTypeHint.DOCK)
        self.set_skip_taskbar_hint(True)
        self.set_skip_pager_hint(True)
        self.set_position(Gtk.WindowPosition.CENTER)
        self.set_default_size(520, 76)
        self.set_resizable(False)

        provider = Gtk.CssProvider()
        provider.load_from_data(CSS)
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(), provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

        outer = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=7)
        outer.get_style_context().add_class("dock")
        self.add(outer)
        self.add_launcher(outer, "⌘", "Applications", self.show_apps)
        self.add_launcher(outer, "⌕", "Search", self.search)
        self.add_launcher(outer, "⌂", "Files", lambda: self.launch(["thunar"]))
        self.add_launcher(outer, "◎", "Web", lambda: self.launch(["xdg-open", "https://www.google.com"]))
        self.add_launcher(outer, "⚙", "Settings", lambda: self.launch(["xfce4-settings-manager"]))
        self.add_launcher(outer, "✦", "Arya Tool", self.open_assistant)

    def add_launcher(self, parent, glyph, tooltip, callback):
        button = Gtk.Button(label=glyph)
        button.set_tooltip_text(tooltip)
        button.set_size_request(58, 56)
        button.connect("clicked", lambda *_: callback())
        parent.pack_start(button, False, False, 0)

    def launch(self, argv):
        try:
            subprocess.Popen(argv, start_new_session=True)
        except (OSError, ValueError) as exc:
            self.notify("Could not launch", str(exc))

    def notify(self, title, message):
        dialog = Gtk.MessageDialog(
            transient_for=self, flags=0, message_type=Gtk.MessageType.INFO,
            buttons=Gtk.ButtonsType.OK, text=title
        )
        dialog.format_secondary_text(message)
        dialog.run()
        dialog.destroy()

    def show_apps(self):
        dialog = Gtk.Dialog(title="Arya Applications", transient_for=self, flags=0)
        dialog.add_button("Close", Gtk.ResponseType.CLOSE)
        box = dialog.get_content_area()
        box.set_spacing(8)
        box.set_border_width(14)
        apps = [
            ("File Manager", ["thunar"]),
            ("Settings", ["xfce4-settings-manager"]),
            ("Terminal", ["xfce4-terminal"]),
            ("Web Browser", ["xdg-open", "https://www.google.com"]),
        ]
        for name, argv in apps:
            button = Gtk.Button(label=name)
            button.connect("clicked", lambda _, args=argv: self.launch(args))
            box.pack_start(button, False, False, 0)
        dialog.show_all()
        dialog.run()
        dialog.destroy()

    def search(self):
        dialog = Gtk.Dialog(title="Search", transient_for=self, flags=0)
        dialog.add_button("Cancel", Gtk.ResponseType.CANCEL)
        dialog.add_button("Search", Gtk.ResponseType.OK)
        entry = Gtk.Entry()
        entry.set_placeholder_text("Search the web")
        entry.set_activates_default(True)
        dialog.get_content_area().pack_start(entry, True, True, 12)
        dialog.set_default_response(Gtk.ResponseType.OK)
        dialog.show_all()
        if dialog.run() == Gtk.ResponseType.OK:
            query = entry.get_text().strip()
            if query:
                url = "https://www.google.com/search?q=" + quote_plus(query)
                self.launch(["xdg-open", url])
        dialog.destroy()

    def open_assistant(self):
        candidates = []
        configured = os.environ.get("ARYA_TOOL_PATH")
        if configured:
            candidates.append(Path(configured).expanduser())
        candidates.extend([
            Path(__file__).resolve().parents[2] / "arya-tool" / "arya_tool.py",
            Path("/usr/share/arya-os/arya-tool/arya_tool.py"),
        ])
        script = next((p for p in candidates if p.is_file()), None)
        python = shutil.which("python3")
        if script is None or python is None:
            self.notify("Arya Tool unavailable", "The Arya Tool program could not be found.")
            return
        self.launch([python, str(script)])

if __name__ == "__main__":
    win = AryaDock()
    win.connect("destroy", Gtk.main_quit)
    win.show_all()
    Gtk.main()
