# Building Arya OS

## Automated build (recommended)

1. Open the repository's **Actions** tab.
2. Select **Build Arya OS ISO**.
3. Press **Run workflow** and confirm the `main` branch.
4. Wait for the job to finish. A successful build has a green check mark.
5. Open the completed run and download the `arya-os-amd64-iso` artifact.

The artifact is a GitHub Actions ZIP containing the ISO, checksum and build log. Extract it before using the ISO.

## What this first image is

This milestone creates a Debian 13 (Trixie) amd64 XFCE live image for initial boot and hardware checks. It is not yet the finished Arya OS desktop, and it does not yet include the custom dock, Start menu, widgets, Arya Tool, Gaming Mode or a tested disk installer.

The build is configured as an ISO hybrid image, which is intended to support legacy BIOS boot. A successful CI build does not prove that the image boots on the physical Dell laptop.

## Safety

- Do not install to or repartition the laptop's internal drive during initial testing.
- Do not write the ISO to a USB drive until explicitly instructed. Writing an image erases the selected USB drive.
- First boot in a virtual machine; then test a USB live session while leaving the internal disk untouched.
- Save the build log and report any failed Actions step.

## Local build

On a Debian 13 amd64 build host with adequate free disk space, install `live-build`, `debootstrap`, `xorriso` and `squashfs-tools`, then follow the same `lb config` and `lb build` commands in `.github/workflows/build-iso.yml`.
