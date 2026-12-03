#!/usr/bin/env python3
"""Arya Tool: lightweight GTK3 assistant with an optional OpenAI-compatible API.

No computer-control tools are exposed. API calls happen only after the user
configures a provider and presses Send. Secrets are stored in a 0600 config.
"""
import base64
import json
import mimetypes
import os
import threading
import urllib.error
import urllib.request
from pathlib import Path

import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, Gdk, GLib

APP_DIR = Path(os.environ.get("XDG_CONFIG_HOME", str(Path.home() / ".config"))) / "arya-tool"
CONFIG_FILE = APP_DIR / "config.json"
MAX_TEXT_ATTACHMENT = 120_000
MAX_IMAGE_ATTACHMENT = 8 * 1024 * 1024
SYSTEM_PROMPT = (
    "You are Arya, the helpful assistant built into Arya OS. "
    "Respond in the language used by the user. Be clear and practical. "
    "You cannot access or control the user's computer. Never claim that you "
    "ran commands, changed files, or inspected the device."
)

CSS = b"""
window { background: #171827; color: #f4f2ff; }
.subtitle { color: #aaa8c2; }
textview, textview text { background: #202238; color: #f4f2ff; }
entry { background: #252941; color: #f4f2ff; border-radius: 12px; padding: 10px; }
button { background: #39365d; color: #fff; border: 0; border-radius: 10px; padding: 8px 12px; }
button:disabled { color: #888; }
"""

def load_config():
    try:
        data = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
        return {
            "endpoint": str(data.get("endpoint", "https://api.openai.com/v1/chat/completions")).strip(),
            "model": str(data.get("model", "gpt-4o-mini")).strip(),
            "api_key": str(data.get("api_key", "")).strip(),
        }
    except (OSError, ValueError, TypeError):
        return {"endpoint": "https://api.openai.com/v1/chat/completions",
                "model": "gpt-4o-mini", "api_key": ""}

def save_config(config):
    APP_DIR.mkdir(parents=True, exist_ok=True)
    try:
        APP_DIR.chmod(0o700)
    except OSError:
        pass
    temp = CONFIG_FILE.with_suffix(".tmp")
    temp.write_text(json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8")
    temp.chmod(0o600)
    temp.replace(CONFIG_FILE)
    CONFIG_FILE.chmod(0o600)

def image_data_url(path):
    mime = mimetypes.guess_type(path)[0] or "application/octet-stream"
    raw = Path(path).read_bytes()
    if len(raw) > MAX_IMAGE_ATTACHMENT:
        raise ValueError("Image is larger than 8 MB.")
    if not mime.startswith("image/"):
        raise ValueError("Only image attachments are supported as images.")
    return "data:" + mime + ";base64," + base64.b64encode(raw).decode("ascii")

class AryaTool(Gtk.Window):
    def __init__(self):
        super().__init__(title="Arya Tool")
        screen = Gdk.Screen.get_default()
        monitor = screen.get_primary_monitor() if screen else -1
        if screen and monitor >= 0:
            geometry = screen.get_monitor_geometry(monitor)
            self.panel_width = max(420, geometry.width // 2)
            self.panel_height = geometry.height
            self.set_default_size(self.panel_width, self.panel_height)
        else:
            self.panel_width, self.panel_height = 540, 720
            self.set_default_size(self.panel_width, self.panel_height)
        self.set_keep_above(True)
        self.set_type_hint(Gdk.WindowTypeHint.UTILITY)
        self.connect("realize", self.place_panel)
        self.config = load_config()
        self.messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        self.attachments = []
        self.busy = False

        provider = Gtk.CssProvider()
        provider.load_from_data(CSS)
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(), provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        root.set_border_width(16)
        self.add(root)

        top = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        heading = Gtk.Label()
        heading.set_markup('<span size="large" weight="bold">✦ Arya Tool</span>')
        heading.set_xalign(0)
        top.pack_start(heading, True, True, 0)
        settings = Gtk.Button(label="Settings")
        settings.connect("clicked", self.open_settings)
        top.pack_end(settings, False, False, 0)
        root.pack_start(top, False, False, 0)

        self.status = Gtk.Label(label=self.connection_status())
        self.status.get_style_context().add_class("subtitle")
        self.status.set_xalign(0)
        root.pack_start(self.status, False, False, 0)

        self.transcript = Gtk.TextView()
        self.transcript.set_editable(False)
        self.transcript.set_cursor_visible(False)
        self.transcript.set_wrap_mode(Gtk.WrapMode.WORD_CHAR)
        self.buffer = self.transcript.get_buffer()
        self.append("سلام! من آریا هستم. برای شروع، سرویس هوش مصنوعی را از Settings تنظیم کن.\n"
                    "تا وقتی تنظیمات را وارد و ذخیره نکنی، هیچ پیامی از دستگاه خارج نمی‌شود.\n")
        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.AUTOMATIC, Gtk.PolicyType.AUTOMATIC)
        scroll.add(self.transcript)
        root.pack_start(scroll, True, True, 0)

        attach_row = Gtk.Box(spacing=8)
        attach = Gtk.Button(label="پیوست فایل یا تصویر…")
        attach.connect("clicked", self.attach_file)
        attach_row.pack_start(attach, False, False, 0)
        self.attachment_label = Gtk.Label(label="بدون پیوست")
        self.attachment_label.get_style_context().add_class("subtitle")
        self.attachment_label.set_ellipsize(3)
        attach_row.pack_start(self.attachment_label, True, True, 0)
        clear = Gtk.Button(label="پاک‌کردن")
        clear.connect("clicked", self.clear_attachments)
        attach_row.pack_end(clear, False, False, 0)
        root.pack_start(attach_row, False, False, 0)

        entry_row = Gtk.Box(spacing=8)
        self.entry = Gtk.Entry()
        self.entry.set_placeholder_text("پیامت را بنویس…")
        self.entry.connect("activate", self.send)
        entry_row.pack_start(self.entry, True, True, 0)
        self.send_button = Gtk.Button(label="ارسال")
        self.send_button.connect("clicked", self.send)
        entry_row.pack_start(self.send_button, False, False, 0)
        root.pack_start(entry_row, False, False, 0)

        self.cancel_button = Gtk.Button(label="لغو درخواست")
        self.cancel_button.set_sensitive(False)
        self.cancel_button.set_tooltip_text("لغو شبکه‌ای در حال اجرا در نسخه فعلی پشتیبانی نمی‌شود.")
        root.pack_start(self.cancel_button, False, False, 0)

    def place_panel(self, *_):
        screen = Gdk.Screen.get_default()
        if not screen:
            return
        monitor = screen.get_primary_monitor()
        if monitor < 0:
            return
        geometry = screen.get_monitor_geometry(monitor)
        self.move(geometry.x + geometry.width - self.panel_width, geometry.y)

    def connection_status(self):
        if self.config.get("api_key"):
            return "سرویس تنظیم شده — پیام‌ها با فشردن «ارسال» به ارائه‌دهنده انتخابی فرستاده می‌شوند."
        return "آفلاین / تنظیم‌نشده — برای فعال‌کردن چت، Settings را باز کن."

    def append(self, message):
        self.buffer.insert(self.buffer.get_end_iter(), message + ("" if message.endswith("\n") else "\n"))
        mark = self.buffer.create_mark(None, self.buffer.get_end_iter(), False)
        self.transcript.scroll_to_mark(mark, 0.0, True, 0.0, 1.0)

    def open_settings(self, *_):
        dialog = Gtk.Dialog(title="تنظیمات اتصال Arya", transient_for=self, flags=0)
        dialog.add_button("انصراف", Gtk.ResponseType.CANCEL)
        dialog.add_button("ذخیره", Gtk.ResponseType.OK)
        dialog.set_default_size(520, 260)
        box = dialog.get_content_area()
        box.set_spacing(8)
        box.set_border_width(14)

        def add_field(label, value, secret=False):
            box.pack_start(Gtk.Label(label=label, xalign=0), False, False, 0)
            field = Gtk.Entry()
            field.set_text(value)
            if secret:
                field.set_visibility(False)
                field.set_input_purpose(Gtk.InputPurpose.PASSWORD)
            box.pack_start(field, False, False, 0)
            return field

        endpoint = add_field("نشانی کامل API (سازگار با OpenAI Chat Completions)",
                             self.config["endpoint"])
        model = add_field("نام مدل", self.config["model"])
        key = add_field("کلید API (روی همین دستگاه ذخیره می‌شود)", self.config["api_key"], True)
        note = Gtk.Label(label="کلید را در مخزن GitHub یا گفتگو ارسال نکن. فقط از ارائه‌دهنده‌ای استفاده کن که به آن اعتماد داری.")
        note.set_line_wrap(True)
        note.set_xalign(0)
        box.pack_start(note, False, False, 4)
        dialog.show_all()
        response = dialog.run()
        if response == Gtk.ResponseType.OK:
            new = {"endpoint": endpoint.get_text().strip(),
                   "model": model.get_text().strip(),
                   "api_key": key.get_text().strip()}
            if not new["endpoint"].startswith("https://") and not new["endpoint"].startswith("http://127.0.0.1"):
                self.append("خطا: نشانی API باید HTTPS باشد (به‌جز سرویس محلی روی 127.0.0.1).")
            elif not new["model"] or not new["api_key"]:
                self.append("برای اتصال، نام مدل و کلید API لازم است.")
            else:
                try:
                    save_config(new)
                    self.config = new
                    self.status.set_text(self.connection_status())
                    self.append("تنظیمات اتصال روی همین دستگاه ذخیره شد.")
                except OSError as exc:
                    self.append("ذخیره تنظیمات ناموفق بود: " + str(exc))
        dialog.destroy()

    def attach_file(self, *_):
        chooser = Gtk.FileChooserDialog(
            title="انتخاب فایل", parent=self, action=Gtk.FileChooserAction.OPEN
        )
        chooser.add_buttons("انصراف", Gtk.ResponseType.CANCEL,
                            "انتخاب", Gtk.ResponseType.OK)
        filt = Gtk.FileFilter()
        filt.set_name("فایل‌های متنی و تصویری")
        for pattern in ("*.txt", "*.md", "*.py", "*.json", "*.log", "*.csv",
                        "*.png", "*.jpg", "*.jpeg", "*.webp", "*.gif"):
            filt.add_pattern(pattern)
        chooser.add_filter(filt)
        if chooser.run() == Gtk.ResponseType.OK:
            path = chooser.get_filename()
            if path and path not in self.attachments:
                self.attachments.append(path)
                self.attachment_label.set_text(str(len(self.attachments)) + " فایل انتخاب شد")
                self.append("فایل برای ارسال انتخاب شد: " + Path(path).name +
                            " — فقط همراه پیام بعدی ارسال می‌شود.")
        chooser.destroy()

    def clear_attachments(self, *_):
        self.attachments.clear()
        self.attachment_label.set_text("بدون پیوست")

    def build_user_content(self, message, paths):
        image_parts = []
        text_parts = []
        for path in paths:
            mime = mimetypes.guess_type(path)[0] or ""
            if mime.startswith("image/"):
                image_parts.append({"type": "image_url",
                                    "image_url": {"url": image_data_url(path)}})
            else:
                data = Path(path).read_text(encoding="utf-8", errors="replace")
                if len(data) > MAX_TEXT_ATTACHMENT:
                    data = data[:MAX_TEXT_ATTACHMENT] + "\n[متن به دلیل محدودیت اندازه کوتاه شد]"
                text_parts.append("\n\n[محتوای فایل " + Path(path).name + "]\n" + data)
        prompt = message + "".join(text_parts)
        if image_parts:
            return [{"type": "text", "text": prompt or "لطفاً تصویر پیوست‌شده را بررسی کن."}] + image_parts
        return prompt

    def send(self, *_):
        message = self.entry.get_text().strip()
        if not message and not self.attachments:
            return
        if self.busy:
            return
        if not self.config.get("api_key"):
            self.append("ابتدا در Settings نشانی API، مدل و کلید API را تنظیم کن. پیام هنوز ارسال نشده است.")
            return
        try:
            content = self.build_user_content(message, list(self.attachments))
        except (OSError, ValueError) as exc:
            self.append("خواندن پیوست ناموفق بود: " + str(exc))
            return

        self.messages.append({"role": "user", "content": content})
        self.append("شما: " + (message or "فایل(های) پیوست‌شده"))
        self.entry.set_text("")
        self.clear_attachments()
        self.set_busy(True)
        payload = {
            "model": self.config["model"],
            "messages": self.messages,
            "temperature": 0.4,
        }
        threading.Thread(target=self.request_answer, args=(payload,), daemon=True).start()

    def set_busy(self, busy):
        self.busy = busy
        self.send_button.set_sensitive(not busy)
        self.entry.set_sensitive(not busy)
        self.status.set_text("در حال دریافت پاسخ…" if busy else self.connection_status())

    def request_answer(self, payload):
        try:
            endpoint = self.config["endpoint"]
            req = urllib.request.Request(
                endpoint,
                data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
                headers={"Content-Type": "application/json",
                         "Authorization": "Bearer " + self.config["api_key"]},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=90) as response:
                result = json.loads(response.read(4 * 1024 * 1024).decode("utf-8"))
            answer = result["choices"][0]["message"]["content"]
            if isinstance(answer, list):
                answer = "\n".join(part.get("text", "") for part in answer if isinstance(part, dict))
            if not isinstance(answer, str) or not answer.strip():
                raise ValueError("پاسخ متنی معتبری از سرویس دریافت نشد.")
            GLib.idle_add(self.finish_answer, answer.strip(), None)
        except urllib.error.HTTPError as exc:
            detail = exc.read(2000).decode("utf-8", errors="replace")
            GLib.idle_add(self.finish_answer, None, "خطای سرویس (" + str(exc.code) + "): " + detail)
        except (urllib.error.URLError, TimeoutError, OSError, ValueError, KeyError, IndexError, TypeError) as exc:
            GLib.idle_add(self.finish_answer, None, "ارتباط ناموفق بود: " + str(exc))

    def finish_answer(self, answer, error):
        if error:
            self.append("آریا: " + error)
            if len(self.messages) > 1 and self.messages[-1]["role"] == "user":
                self.messages.pop()
        else:
            self.messages.append({"role": "assistant", "content": answer})
            self.append("آریا: " + answer)
        self.set_busy(False)
        return False

if __name__ == "__main__":
    win = AryaTool()
    win.connect("destroy", Gtk.main_quit)
    win.show_all()
    Gtk.main()
