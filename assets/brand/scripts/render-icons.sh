#!/usr/bin/env bash
# Rasterise the Astro brand SVG masters into the PNG sizes macOS needs.
#
# Requires: rsvg-convert (brew install librsvg), iconutil (ships with macOS).
#
# Usage (from repo root):
#   bash assets/brand/scripts/render-icons.sh
#
# Writes into assets/brand/build/ (git-ignored -- regenerate, don't commit):
#   build/AstroIcon.iconset/*.png   -- the 10 sizes .icns requires
#   build/AstroIcon.icns            -- built via iconutil
#   build/preview/*.png             -- a few sizes for eyeballing before shipping
#
# This script does NOT touch src-tauri/icons/ -- wiring the new mark into the
# live app is a separate, deliberate step (it changes what's on the user's
# Dock and in their Finder, so it shouldn't happen as a side effect of a
# rasterisation script).
set -euo pipefail

BRAND_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
MASTER="$BRAND_DIR/icon/astro-icon-master.svg"
MENUBAR="$BRAND_DIR/menubar/astro-menubar-template.svg"
BUILD="$BRAND_DIR/build"
ICONSET="$BUILD/AstroIcon.iconset"

command -v rsvg-convert >/dev/null || { echo "rsvg-convert not found (brew install librsvg)" >&2; exit 1; }

rm -rf "$ICONSET"
mkdir -p "$ICONSET" "$BUILD/preview" "$BUILD/menubar"

# Standard macOS .iconset contents: base size, then @2x for each.
declare -a sizes=(16 32 128 256 512)
for s in "${sizes[@]}"; do
  d=$((s * 2))
  rsvg-convert -w "$s" -h "$s" "$MASTER" -o "$ICONSET/icon_${s}x${s}.png"
  rsvg-convert -w "$d" -h "$d" "$MASTER" -o "$ICONSET/icon_${s}x${s}@2x.png"
done

if command -v iconutil >/dev/null; then
  iconutil -c icns "$ICONSET" -o "$BUILD/AstroIcon.icns"
  echo "wrote $BUILD/AstroIcon.icns"
else
  echo "iconutil not found (macOS only) -- .iconset is ready, skipped .icns" >&2
fi

# Full-size preview, useful for a quick look without opening every PNG.
rsvg-convert -w 1024 -h 1024 "$MASTER" -o "$BUILD/preview/icon-1024.png"
rsvg-convert -w 128 -h 128 "$MASTER" -o "$BUILD/preview/icon-128.png"
rsvg-convert -w 16 -h 16 "$MASTER" -o "$BUILD/preview/icon-16.png"

# Menu-bar / notch template images. macOS menu-bar icons are specified in
# points, not pixels: 16-18pt is typical, so render both the 1x and 2x
# (Retina) raster for 16pt and 18pt. Name ends in "Template" so AppKit
# auto-detects it (NSImage with a name ending "Template" is treated as a
# template image automatically; Tauri's tray-icon API also accepts this
# convention -- see README for the exact call).
for pt in 16 18; do
  rsvg-convert -w "$pt" -h "$pt" "$MENUBAR" -o "$BUILD/menubar/astro-menubarTemplate-${pt}pt.png"
  d=$((pt * 2))
  rsvg-convert -w "$d" -h "$d" "$MENUBAR" -o "$BUILD/menubar/astro-menubarTemplate-${pt}pt@2x.png"
done

echo "done -- see $BUILD"
