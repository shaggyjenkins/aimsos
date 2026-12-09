#!/usr/bin/env bash
# AIMS-OS live image build. Run as root on a Debian 13 (trixie) machine or VM.
# Usage: sudo ./build.sh [red|blue]      (default theme: red)
set -euo pipefail

THEME="${1:-red}"
case "$THEME" in red|blue) ;; *) echo "theme must be red or blue" >&2; exit 2;; esac

HERE="$(cd "$(dirname "$0")" && pwd)"
WORK="$HERE/build/work"

if [ "$(id -u)" -ne 0 ]; then echo "run as root (sudo ./build.sh)" >&2; exit 1; fi
for t in lb debootstrap xorriso mksquashfs; do
  command -v "$t" >/dev/null || { echo "missing: $t  (apt install live-build debootstrap xorriso squashfs-tools)" >&2; exit 1; }
done

rm -rf "$WORK"; mkdir -p "$WORK"
cp -a "$HERE/config" "$WORK/config"
cp -a "$HERE/auto" "$WORK/auto"
cd "$WORK"

# Default theme for this image (a system setting; changeable after boot).
echo "theme = \"$THEME\"" > config/includes.chroot/etc/aims-os/system.toml

lb clean --purge >/dev/null 2>&1 || true
lb config
lb build 2>&1 | tee "$HERE/build/build.log"

mkdir -p "$HERE/build/out"
ISO="$(ls -1 "$WORK"/*.iso | head -1)"
OUT="$HERE/build/out/aims-os-live-$THEME-$(date +%Y%m%d).iso"
mv "$ISO" "$OUT"
( cd "$HERE/build/out" && sha256sum "$(basename "$OUT")" > "$(basename "$OUT").sha256" )
echo "built: $OUT"
