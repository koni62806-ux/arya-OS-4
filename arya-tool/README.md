# Arya Tool

Arya Tool is a lightweight GTK3 assistant panel for Arya OS.

## Current functionality
- Persian-friendly chat interface.
- Optional connection to an OpenAI-compatible Chat Completions endpoint.
- Provider URL, model name and API key configured in the app.
- API key stored locally under `~/.config/arya-tool/config.json` with restrictive file permissions (0600); it is never committed by this project.
- Text attachments (`.txt`, `.md`, `.py`, `.json`, `.log`, `.csv`) and common image attachments. Attachments are sent only with the next message after the user presses Send.
- Network requests run off the GTK UI thread and have a 90-second timeout.
- Clear error messages for missing configuration and provider/network failures.

## Run
```bash
python3 arya-tool/arya_tool.py
```

Dependencies: Python 3, PyGObject, GTK 3. Debian packages: `python3-gi gir1.2-gtk-3.0`.

## Configure
Open **Settings** inside the app and enter:
1. Full Chat Completions API URL (HTTPS; localhost HTTP is permitted for a local model server).
2. Model identifier supported by that provider.
3. API key issued by that provider.

Do not paste API keys into GitHub, source files, screenshots, or public chats. The user is responsible for provider charges, privacy terms, and data handling. When Send is pressed, the message and selected attachments are sent to the configured endpoint.

## Explicit limitations
- No API provider or key is bundled; chat is unavailable until configured.
- The API implementation targets OpenAI-compatible `/chat/completions` JSON APIs. Provider-specific authentication or schemas may need adaptation.
- No shell execution, file modification, package installation, device control, screenshot capture, or background agent is enabled.
- File attachments are read locally and sent only after explicit Send. Large text files are truncated; images over 8 MB are rejected.
- This is an initial usable application, not yet the final half-screen edge-attached visual design. It still needs runtime testing on the target laptop.
