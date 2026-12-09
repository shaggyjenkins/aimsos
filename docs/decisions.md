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
| Theme | System setting, red or blue | decided |
| Window manager | Window Maker as placeholder: it is the NeXTSTEP-style WM and ships in Debian | **open**: needs a test of the global menu and a right-side Dock |
| Installer | Calamares, after the live image works | later |
| Local LLM | Optional, small quantized model, CPU only | later |

## Reference hardware
HP Pro 3515, 8 GB RAM, GeForce GTX 560 Ti (Fermi), 250 GB SSD. Likely legacy BIOS; the hybrid ISO covers BIOS and UEFI.
CPU and screen resolution not yet confirmed.
