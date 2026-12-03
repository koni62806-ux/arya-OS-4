# Arya Tool

Arya Tool is developed in parallel with Arya Desktop. The first milestone is a lightweight GTK3 assistant panel with a chat interface and attachment selection. A real language-model backend and computer-control tools are separate milestones and must not be represented as active until configured and tested.

## Run

```bash
python3 arya-tool/arya_tool.py
```

Dependencies: Python 3, PyGObject, GTK 3. Debian package: `python3-gi gir1.2-gtk-3.0`.

## Planned integration
- Secure provider configuration (never commit API keys).
- Image/file upload to a configured provider, only after explicit user action.
- Permissioned tools with confirmation before commands that modify files, install packages, or access sensitive data.
- Auditable action history and cancel control.
