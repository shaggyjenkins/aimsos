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
| Window manager | Window Maker as placeholder: it is the NeXTSTEP-style WM and ships in Debian | **open**: needs a test of the global menu and a right-side Dock |
| Software | Debian apt plus Flatpak with the Flathub remote; `aims-apps` searches both. A graphical AIMS Apps module comes later. Snap is not used | decided |
| Installer | Calamares, after the live image works | later |
| Local LLM | Optional, small quantized model, CPU only | later |

## Goal
AIMS-OS is the perfected version of the AIMS in use today (v1). Every v1 feature, tile and rule must be accounted for in AIMS-OS: kept, improved, or deliberately dropped with a reason. See `docs/tile-contract.md` section 11 for the tile-by-tile mapping.

## Reference hardware
HP Pro 3515, 8 GB RAM, GeForce GTX 560 Ti (Fermi), 250 GB SSD. Likely legacy BIOS; the hybrid ISO covers BIOS and UEFI.
CPU and screen resolution not yet confirmed.
