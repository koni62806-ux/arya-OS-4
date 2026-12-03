# Arya OS

**Modern. Familiar. Yours.**

Arya OS is a lightweight, Debian-based 64-bit desktop operating system designed around a calm, polished desktop experience. The visual direction combines a macOS-inspired icon language, familiar Windows 11 workflows, and a console-style launcher experience.

> **Project status:** Early development / scaffold. This repository does not yet contain a bootable ISO. Features are not considered implemented until code exists and they pass documented tests.

## Design reference

The owner's supplied concept image is the primary visual reference:
- Mountain-lake wallpaper with centered Arya OS identity.
- Translucent centered dock with app launcher, search, file manager and pinned apps.
- Frosted-glass Start menu with search, navigation, pinned apps and recommendations.
- Settings app with a clear category sidebar and system overview.
- Widget/control center with clock, weather, resource meters, calendar and quick actions.
- Clean file manager with consistent custom icons.

Use original artwork and properly licensed assets; do not copy proprietary operating-system icons or sounds.

## Hardware-first target

Initial validation target:
- Dell Inspiron 1525
- Intel Pentium Dual-Core T3200 (x86_64)
- 4 GiB RAM
- Intel GM965 / GMA X3100 graphics
- Broadcom BCM4312 wireless
- Marvell Yukon Ethernet
- Legacy BIOS

The first milestone prioritizes a lightweight Debian 13 amd64 base and reliable Legacy BIOS boot. Hardware support must be verified on the actual laptop; do not assume Wi-Fi, graphics acceleration, audio, suspend, or every display mode works.

## Product pillars

- **Arya Desktop:** dock, launcher, settings, widgets, file manager, wallpaper, icons and UI sounds.
- **Arya Tool:** an edge launcher opening a half-screen AI assistant with chat, screenshots/files, coding help, diagnostics and permissioned computer actions.
- **Gaming Mode:** reversible, per-application performance profiles with honest hardware/game compatibility reporting.
- **Compatibility:** Wine/Proton support where applicable; no promise that every Windows application or game will work.

## Repository map

- `docs/` — product, design, hardware and release documentation
- `build/` — reproducible image build configuration
- `desktop/` — desktop shell and user-facing applications
- `arya-tool/` — AI assistant
- `control-center/` — ChatGPT-style web control panel prototype
- `gaming-mode/` — performance profiles
- `assets/` — original wallpapers, icons and sounds
- `tests/` — automated checks and hardware validation

## Safety and development rules

1. Keep the existing Windows installation untouched during early development.
2. Build and validate images in CI and a virtual machine before USB testing.
3. Writing an image to a USB drive erases that USB drive; warn clearly before doing so.
4. Never claim a feature or hardware capability works until it has been tested.
5. Never commit API keys, passwords, private screenshots or user documents.
6. AI computer-control actions must be visible, permissioned and require confirmation for risky operations.
7. Give the owner short, numbered beginner-friendly instructions.

## Milestones

1. Repository and build foundation.
2. Bootable Debian live image, tested in a VM.
3. Legacy BIOS and target-laptop hardware validation.
4. Arya desktop shell and visual identity.
5. Arya Tool.
6. Gaming Mode and compatibility testing.

See [the restart plan](docs/RESTART-PLAN.md), [design reference](docs/DESIGN-REFERENCE.md), [hardware target](docs/HARDWARE-TARGET.md), and [Arya Control Center](control-center/README.md).
