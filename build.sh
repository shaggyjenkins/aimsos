#!/usr/bin/env bash
# AIMS-OS live image build. Run as root on a Debian 13 (trixie) machine or VM.
# Usage: sudo ./build.sh [dark|light] [xfce|plasma|wmaker] [dev]
#   appearance: dark (red accent, default) or light (blue accent); red=dark, blue=light
#   variant:    which desktop to build (default xfce). wmaker is the legacy skeleton.
#   dev:        add nodejs/git and the aims-dev helper (installs Claude Code after boot). Not for release images.
set -euo pipefail

MODE="${1:-dark}"
case "$MODE" in red) MODE=dark;; blue) MODE=light;; esac
case "$MODE" in dark|light) ;; *) echo "appearance must be dark (red) or light (blue)" >&2; exit 2;; esac
VARIANT="${2:-xfce}"
DEV=""; [ "${3:-}" = "dev" ] && DEV="-dev"

HERE="$(cd "$(dirname "$0")" && pwd)"
WORK="$HERE/build/work"

if [ "$(id -u)" -ne 0 ]; then echo "run as root (sudo ./build.sh)" >&2; exit 1; fi
for t in lb debootstrap xorriso mksquashfs convert; do
  command -v "$t" >/dev/null || { echo "missing: $t  (apt install live-build debootstrap xorriso squashfs-tools imagemagick)" >&2; exit 1; }
done

[ -d "$HERE/variants/$VARIANT" ] || { echo "unknown variant '$VARIANT' (xfce, plasma, wmaker)" >&2; exit 2; }

rm -rf "$WORK"; mkdir -p "$WORK"
cp -a "$HERE/config" "$WORK/config"
cp -a "$HERE/auto" "$WORK/auto"
# Overlay the chosen desktop on the shared base.
cp -a "$HERE/variants/$VARIANT/." "$WORK/config/"
# Dev builds add the Claude Code helper and its prerequisites.
[ -n "$DEV" ] && cp -a "$HERE/dev/." "$WORK/config/"
cd "$WORK"

# Default appearance and desktop for this image (system settings; appearance changeable after boot).
printf 'mode = "%s"\nvariant = "%s"\n' "$MODE" "$VARIANT" > config/includes.chroot/etc/aims-os/system.toml

# Wallpapers: shrink and rename the originals from branding/wallpaper/{dark,light}.
for m in dark light; do
  dest="config/includes.chroot/usr/share/aims-os/wallpapers/$m"; mkdir -p "$dest"
  for f in "$HERE"/branding/wallpaper/$m/*.png; do
    [ -e "$f" ] || continue
    name="$(basename "$f" .png | sed -E 's/^AIMS Space Wallpapers - [0-9]+ - //; s/ - (Dark|Light)$//')"
    convert "$f" -background black -alpha remove -alpha off -resize '2560x1440>' -quality 88 "$dest/$name.jpg"
  done
done

# Browser: Chromium (Debian package). Google Chrome is not bundled: its terms
# do not allow redistributing it inside our image.
mkdir -p config/archives
rm -f config/archives/google-chrome.*
echo chromium > config/package-lists/browser.list.chroot

lb clean --purge >/dev/null 2>&1 || true
lb config
lb build 2>&1 | tee "$HERE/build/build.log"

mkdir -p "$HERE/build/out"
ISO="$(ls -1 "$WORK"/*.iso | head -1)"
OUT="$HERE/build/out/aims-os-live-$VARIANT-$MODE$DEV-$(date +%Y%m%d).iso"
mv "$ISO" "$OUT"
( cd "$HERE/build/out" && sha256sum "$(basename "$OUT")" > "$(basename "$OUT").sha256" )
echo "built: $OUT"
