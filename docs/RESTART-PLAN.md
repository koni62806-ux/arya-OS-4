# Arya OS — Restart Plan

## Goal
Build a real, installable, lightweight Debian-based operating system matching the owner's supplied Arya OS visual reference. The repository must contain working software, not screenshots presented as implemented features.

## Phase 1 — Reliable base
- Audit Debian live-build configuration and select a reproducible Debian 13 amd64 base.
- Build a Live ISO in GitHub Actions.
- Validate ISO structure, checksum and Legacy BIOS boot path.
- Boot in a virtual machine before any physical USB test.
- Record installer, display, keyboard, storage, Ethernet, Wi-Fi firmware and audio results.

## Phase 2 — Arya Desktop
Implement the wallpaper/branding, dock, Start menu, settings, widgets/control center, file manager, icon theme, animations and gentle UI sounds as working components. Keep the shell lightweight enough for the 4 GiB target laptop.

## Phase 3 — Arya Tool
Build a persistent edge launcher and half-screen assistant panel with chat, image/file attachments, coding support, system diagnostics and permissioned computer actions. Keep API credentials out of Git. Require confirmation for risky commands and sensitive file transmission.

## Phase 4 — Gaming Mode
Implement reversible per-application profiles. Measure changes and show unsupported optimizations. Do not promise high-end gaming on Intel GMA X3100. Wine/Proton and anti-cheat compatibility are application-specific.

## Release gates
- CI build succeeds reproducibly.
- ISO passes structural and checksum validation.
- VM boots live desktop and installer.
- Owner confirms USB boot without modifying the internal disk.
- Target hardware tests are recorded with limitations.

## Safety
Never tell the owner to erase or repartition the internal disk as an early test. USB image writing erases the selected USB. Preserve Windows until the owner explicitly chooses an installation plan after successful testing.
