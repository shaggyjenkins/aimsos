# AIMS-OS decisions

Product name: **AIMS-OS**. Repo: `aimsos`. License: GPL-3.0.

| Decision | Choice | Status |
|---|---|---|
| Base | Debian 13 (trixie), amd64 | decided |
| First deliverable | Live ISO only, no installer | decided |
| Image strategy | One generic image, hardware detected at boot | decided |
| Graphics | Open drivers (nouveau, amdgpu, modesetting). Nvidia proprietary is out: Fermi cards are unsupported by current drivers | decided |
| Tiles | Modules inside one host (aims-core); can be disabled and re-enabled | decided |
| Meta, YouTube | Direct APIs, one daemon/module each | decided |
| Appearance | System setting: **Dark (red accent)** or **Light (blue accent)**, matching the two logos and the wallpaper sets | decided |
| Browser | Chromium (Debian package), default for web and links. Google Chrome is not bundled because its terms don't allow redistribution in our image | decided |
| Wallpapers | 24 AIMS Space wallpapers (12 dark, 12 light) in `branding/wallpaper/{dark,light}`, shrunk to JPEG at build time. Default: 05 Broadcast Tower | decided |
| Desktop | **Xfce** is the desktop for now. Plasma was built and tested side by side on the iMac and parked: Dock panel did not appear, no way to a terminal, Chromium and sign-in locked up, no working login path. The Plasma variant stays in `variants/plasma/` and can be built again later (`build.sh dark plasma`). Window Maker stays as a legacy variant | decided (revisit Plasma later) |
| Software | Debian apt plus Flatpak with the Flathub remote; `aims-apps` searches both. A graphical AIMS Apps module comes later. Snap is not used | decided |
| Audience | Any station, not just HRN. All stream, analytics and social accounts are user-entered in a Connections app; nothing station-specific ships in the image. See `docs/connections.md` | decided |
| Installer | Calamares, after the live image works | later |
| Local LLM | Optional, small quantized model, CPU only | later |

## How we build
Build it, try to break it, rebuild the pieces from what we learned. Each build ships with a test sheet (`docs/variants.md`); what breaks decides the next change. The Xfce variant logs its own panel calibration to `~/.cache/aims-os/panel-calibration.log` so failures come back as data.

## Plasma test, 2026-12-11
Booted and looked right (wallpaper, top bar, tray). Failed on: right-edge Dock panel not created, no terminal reachable from the desktop, Chromium hanging on sign-in. Causes not found (suspects: KWallet with the wallet disabled, KWin compositing on the nouveau Fermi card, panel layout script). Fixes already in the repo but untested: full-height Dock panel, Chromium basic password store. Lesson kept for any desktop: always give a way to open a terminal (shortcut and launcher) that does not depend on the Dock.

## Goal
AIMS-OS is the perfected version of the AIMS in use today (v1). Every v1 feature, tile and rule must be accounted for in AIMS-OS: kept, improved, or deliberately dropped with a reason. See `docs/tile-contract.md` section 11 for the tile-by-tile mapping.

## Reference hardware
HP Pro 3515, 8 GB RAM, GeForce GTX 560 Ti (Fermi), 250 GB SSD. Likely legacy BIOS; the hybrid ISO covers BIOS and UEFI.
CPU and screen resolution not yet confirmed.
