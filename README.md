# AIMS-OS

A Debian-based desktop for webcasters and radio stations.

- **Desktop layer**: minimalist NeXT-style desktop that runs ordinary Debian apps.
- **Tile layer**: Metro-style tiles as desktop widgets, each a module that can be turned off and on.
- **Wall**: an info-wall screensaver that loops through each tile's detail slide.
- **Appearance**: dark (red) or light (blue), a system setting, with the rotating AIMS ring.
- Built on Debian 13. Design: see `docs/`.

Status: early. The first deliverable is a **live ISO** (no installer yet).

## Build the live ISO

On a Debian 13 machine or VM, as root:

    apt install live-build debootstrap xorriso squashfs-tools imagemagick
    sudo ./build.sh dark xfce      # appearance: dark (red) or light (blue); desktop: xfce, plasma or wmaker
    sudo ./build.sh dark plasma
    sudo ./build.sh dark xfce dev   # adds `aims-dev`: installs Claude Code on the running system for debugging

Two desktops are being built side by side to see which one adapts best to the design. Both aim at the NeXT layout (menu top-left, Dock right) without giving up a working desktop. `wmaker` is the old skeleton, kept for reference. See `docs/variants.md` for what to test and what to send back.

The ISO lands in `build/out/` with a SHA-256 file. Test it in QEMU or VirtualBox before writing it to USB.

    qemu-system-x86_64 -m 4096 -enable-kvm -cdrom build/out/aims-os-live-xfce-dark-*.iso

The build has not been run yet. Expect the first run to turn up package-name or config fixes.

## Layout

    auto/       live-build config (distribution, boot, image type)
    config/     shared base: package lists, hooks, files copied into every image
    variants/   per-desktop overlays (xfce, plasma, wmaker) laid over config/ at build time
    tools/      generators for the window-frame and Plasma themes (output is committed)
    branding/   logos (animated SVG) and theme tokens
    aims/       core and tile modules (manifests; see docs/tile-contract.md)
    docs/       design, tile contract, wall loop spec, decisions
    build.sh    one command to build the ISO

## Rules

Never commit databases, API tokens, keys or `.env` files. `.gitignore` blocks them, and images never carry station data or secrets.

License: GPL-3.0.
