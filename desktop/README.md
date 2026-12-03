# Arya Desktop

This directory contains the first implementation track for the Arya desktop experience. The initial target is a lightweight XFCE session on Debian 13 amd64.

## Current scope
- A GTK 3 dock/launcher prototype is being built as a real application, not a static mockup.
- The first prototype uses installed desktop applications and standard desktop-entry discovery.
- Visual polish, custom artwork, settings integration, widget center and PS5-inspired full-screen navigation will be layered in after the prototype runs reliably on the target hardware.

## Development
Run the prototype with:

```bash
python3 desktop/arya-dock/arya_dock.py
```

Dependencies: Python 3, PyGObject, GTK 3. On Debian: `python3-gi gir1.2-gtk-3.0`.
