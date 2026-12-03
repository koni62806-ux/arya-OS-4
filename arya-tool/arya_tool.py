#!/usr/bin/env python3
"""Arya Tool GTK3 panel prototype. AI service and device control are not connected."""
import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, Gdk

CSS = b"""
window { background: #171827; color: #f4f2ff; }
.subtitle { color: #aaa8c2; }
textview, textview text { background: #202238; color: #f4f2ff; }
entry { background: #252941; color: #f4f2ff; border-radius: 12px; padding: 10px; }
button { background: #39365d; color: #fff; border: 0; border-radius: 10px; padding: 8px 12px; }
"""

class AryaTool(Gtk.Window):
    def __init__(self):
        super().__init__(title="Arya Tool")
        self.set_default_size(520, 680)
        self.set_position(Gtk.WindowPosition.CENTER)
        self.set_type_hint(Gdk.WindowTypeHint.UTILITY)

        provider = Gtk.CssProvider()
        provider.load_from_data(CSS)
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(), provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        root.set_border_width(18)
        self.add(root)

        heading = Gtk.Label()
        heading.set_markup('<span size="large" weight="bold">✦ Arya Tool</span>')
        heading.set_xalign(0)
        root.pack_start(heading, False, False, 0)

        sub = Gtk.Label(label="Your desktop companion")
        sub.get_style_context().add_class("subtitle")
        sub.set_xalign(0)
        root.pack_start(sub, False, False, 0)

        self.transcript = Gtk.TextView()
        self.transcript.set_editable(False)
        self.transcript.set_cursor_visible(False)
        self.transcript.set_wrap_mode(Gtk.WrapMode.WORD_CHAR)
        self.buffer = self.transcript.get_buffer()
        self.append(
            "Arya Tool prototype is running.\n\n"
            "The AI service is not connected yet. This build does not control "
            "your computer. Messages stay local in this prototype.\n"
        )

        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.AUTOMATIC, Gtk.PolicyType.AUTOMATIC)
        scroll.add(self.transcript)
        root.pack_start(scroll, True, True, 0)

        actions = Gtk.Box(spacing=8)
        attach = Gtk.Button(label="Attach file…")
        attach.connect("clicked", self.attach_file)
        actions.pack_start(attach, False, False, 0)
        root.pack_start(actions, False, False, 0)

        row = Gtk.Box(spacing=8)
        self.entry = Gtk.Entry()
        self.entry.set_placeholder_text("Write a message…")
        self.entry.connect("activate", self.send)
        row.pack_start(self.entry, True, True, 0)
        send_button = Gtk.Button(label="Send")
        send_button.connect("clicked", self.send)
        row.pack_start(send_button, False, False, 0)
        root.pack_start(row, False, False, 0)

    def append(self, message):
        self.buffer.insert(self.buffer.get_end_iter(), message)
        mark = self.buffer.create_mark(None, self.buffer.get_end_iter(), False)
        self.transcript.scroll_to_mark(mark, 0.0, True, 0.0, 1.0)

    def send(self, *_):
        message = self.entry.get_text().strip()
        if not message:
            return
        self.append(
            "\nYou: " + message +
            "\nArya: The assistant backend is not connected yet. "
            "Your message has not been sent to an online service.\n"
        )
        self.entry.set_text("")

    def attach_file(self, *_):
        chooser = Gtk.FileChooserDialog(
            title="Choose a file", parent=self,
            action=Gtk.FileChooserAction.OPEN
        )
        chooser.add_buttons(
            "Cancel", Gtk.ResponseType.CANCEL,
            "Select", Gtk.ResponseType.OK
        )
        if chooser.run() == Gtk.ResponseType.OK:
            filename = chooser.get_filename()
            if filename:
                self.append("\nSelected locally (not uploaded): " + filename + "\n")
        chooser.destroy()

if __name__ == "__main__":
    win = AryaTool()
    win.connect("destroy", Gtk.main_quit)
    win.show_all()
    Gtk.main()
