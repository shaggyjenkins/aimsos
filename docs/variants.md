# Desktop variants: what to test

Two live ISOs, same shared base (boot screens, wallpapers, Chromium, Flatpak, firmware, audio), different desktops.

    sudo ./build.sh dark xfce
    sudo ./build.sh dark plasma
    sudo ./build.sh light xfce      # and light, once dark behaves

Rule for both: match the design as closely as the desktop allows **without removing function**. Settings, network, sound, power, lock screen, removable drives and printing must all work.

## What each variant is trying to be

| Piece | Design | Xfce | Plasma |
|---|---|---|---|
| Menu | top-left, submenus cascade right | Applications Menu plugin, black bar | Application Menu (kicker) in a 26px top panel |
| Per-app menu | in the menu stack | global menu plugin (GTK apps that export menus) | Global Menu widget |
| Dock | right edge, bevelled square icons | docklike plugin, right edge, transparent | Icons-only Task Manager, right edge |
| Tray and clock | not in the design, needed daily | right end of the top bar | right end of the top bar |
| Windows | black 26px title bar, grey bevelled frame | generated `AIMS-Dark/Light` xfwm4 theme | Breeze decoration, black title bar from the colour scheme |
| Colours | red (dark) / blue (light) | GTK CSS overrides + Adwaita base | `AIMSDark/Light` colour scheme + Global Theme |
| Switch | `aims-theme dark|light` (also in the menu once wired) | same | same |

## Test sheet (about ten minutes, on the iMac)

Boot the USB, then note PASS / FAIL / odd for each. Photos help.

1. **Boot screens**: custom splash shows; login is automatic.
2. **Layout**: menu top-left, Dock right, bar is black, Dock icons are bevelled squares.
3. **Menu**: open it, walk three levels deep. Do submenus cascade to the right?
4. **Dock**: open Chromium and the file manager. Do they appear in the Dock? Can you pin one?
5. **Windows**: black title bar, buttons on the right, resize from the corner, maximise leaves the Dock visible.
6. **Appearance**: switch dark to light and back. Does everything change, or what is left behind?
7. **Wallpaper**: default is 05 Broadcast Tower. Does it follow the appearance?
8. **Network and sound**: Wi-Fi connects, volume control works, sound plays.
9. **Drives**: plug in a USB stick. Does it appear and open?
10. **Power**: lock screen, log out, restart, shut down.
11. **Weight**: how long to desktop, how much RAM idle (`free -m`)?
12. **Chromium**: opens a page, uses the right theme colours.

## Known gaps in these builds

- Qt apps do not follow the GTK colours on Xfce. GTK apps do not follow the Plasma scheme automatically on Plasma.
- Plasma panel layout is applied once, on first login. If the panels look wrong after a theme change, say so; that is a finding.
- Xfce Dock pinning works (confirmed on an iMac): `~/.config/xfce4/panel/docklike-10.rc`, `[user]` `pinned=` takes short ids (`thunar;chromium;...`). Pinning from the Dock menu rewrites it with full `.desktop` paths; both forms load.
- Xfce top bar: with the desktop focused, the global menu shows its own built-in "Desktop" menu (Files, Documents, Music, Pictures, Video open the home folders). That comes from the appmenu plugin, has no off switch, and is not an AIMS-OS item.
- Per-app global menus only show for apps that export one (many GTK apps do, Chromium does not).
- The AIMS wall, tiles and Ask AIMS are not in these builds.

## Send back

- Your answers to the test sheet.
- Xfce only: `cat ~/.cache/aims-os/panel-calibration.log`. It records which panel position codes worked. It runs once per user; `/usr/lib/aims-os/aims-xfce-calibrate --force` runs it again.
- Anything that looked wrong, as a photo.
