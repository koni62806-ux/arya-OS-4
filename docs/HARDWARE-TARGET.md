# Hardware Target and Validation

## Primary target (reported project configuration; verify on device)
| Component | Target |
|---|---|
| Laptop | Dell Inspiron 1525 |
| CPU | Intel Pentium Dual-Core T3200, 2.00 GHz, x86_64 |
| Memory | 4 GiB RAM |
| Graphics | Intel GM965 / GMA X3100 |
| Wi-Fi | Broadcom BCM4312 (reported PCI ID 14e4:4315) |
| Ethernet | Marvell Yukon (reported PCI ID 11ab:4354) |
| Firmware | Legacy BIOS is the first boot target |

## Design implications
- Prefer a lightweight XFCE-based first desktop and avoid heavy compositing by default.
- Keep idle memory and CPU use low; measure rather than guess.
- GMA X3100 is legacy graphics hardware. Modern 3D games, hardware acceleration and high resolutions cannot be guaranteed.
- Broadcom wireless may require an appropriate firmware/driver package and may need wired networking or offline firmware preparation during setup.
- Validate audio, suspend/resume, brightness keys, touchpad, external display and all available display modes on the actual machine.

## Required test record
For each test, record date, kernel, package/firmware versions, exact hardware ID, steps, result and logs.

- [ ] Legacy BIOS boot from VM
- [ ] Live desktop startup
- [ ] Installer launch (do not install to internal disk during initial validation)
- [ ] Display modes and native panel resolution
- [ ] Keyboard, touchpad and storage
- [ ] Ethernet
- [ ] Broadcom Wi-Fi and firmware
- [ ] Audio input/output
- [ ] Suspend/resume
- [ ] CPU/RAM idle measurements
- [ ] USB live boot on physical laptop, with internal disk untouched

## Important limitations
64-bit CPU support does not imply support for every modern application. Wine/Proton compatibility is app-specific. Gaming Mode can adjust supported settings but cannot create missing GPU capabilities or guarantee arbitrary resolution/performance.
