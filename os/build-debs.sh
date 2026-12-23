#!/usr/bin/env bash
# Stage 2: turn first-party files into two Debian packages.
# Usage: os/build-debs.sh OUT_DIR
set -euo pipefail
repo=$(cd "$(dirname "$0")/.." && pwd)
out=${1:?Usage: build-debs.sh OUT_DIR}
version=0.1.0
tmp=$(mktemp -d)
trap 'rm -rf "${tmp:?}"' EXIT
mkdir -p "$out"

control() { # name depends description
  mkdir -p "$tmp/$1/DEBIAN"
  printf 'Package: %s\nVersion: %s\nArchitecture: all\nMaintainer: APNAMACROSASS <noreply@invalid>\nDepends: %s\nDescription: %s\n' \
    "$1" "$version" "$2" "$3" > "$tmp/$1/DEBIAN/control"
}

# Theme
p=$tmp/apna-desktop-theme
control apna-desktop-theme "plasma-workspace, breeze, fonts-inter, fonts-jetbrains-mono, plymouth" \
  "APNAMACROSASS desktop, login and boot theme"
share=$p/usr/share
mkdir -p "$share"/{color-schemes,plasma/look-and-feel,sddm/themes,plymouth/themes,icons/hicolor/scalable/apps} \
  "$share/wallpapers/Apna/contents/images"
python3 "$repo/desktop/make_colors.py" > "$share/color-schemes/ApnaGraphite.colors"
cp -r "$repo/desktop/look-and-feel/org.apna.graphite" "$share/plasma/look-and-feel/"
cp "$share/color-schemes/ApnaGraphite.colors" "$share/plasma/look-and-feel/org.apna.graphite/contents/colors"
cp -r "$repo/desktop/sddm/apna" "$share/sddm/themes/"
cp -r "$repo/desktop/plymouth/apna" "$share/plymouth/themes/"
cp "$repo/branding/logo.svg" "$share/icons/hicolor/scalable/apps/apna-logo.svg"
for size in 1920x1080 2560x1440 3840x2160; do
  rsvg-convert -w "${size%x*}" -h "${size#*x}" "$repo/desktop/wallpaper/apna.svg" \
    -o "$share/wallpapers/Apna/contents/images/$size.png"
done
printf '{"KPlugin":{"Id":"Apna","Name":"Apna Graphite","License":"CC-BY-4.0","Authors":[{"Name":"APNAMACROSASS"}]}}\n' \
  > "$share/wallpapers/Apna/metadata.json"
boot=$share/plymouth/themes/apna
rsvg-convert -w 128 -h 128 "$repo/branding/logo.svg" -o "$boot/logo.png"
for part in track:323A36 bar:14A876; do
  printf '<svg xmlns="http://www.w3.org/2000/svg" width="240" height="4"><rect width="240" height="4" fill="#%s"/></svg>' \
    "${part#*:}" | rsvg-convert -o "$boot/${part%:*}.png"
done

# Dashboard
p=$tmp/apna-dashboard
control apna-dashboard "python3-fastapi, python3-uvicorn, python3-httpx, python3-segno, xdg-utils, systemd" \
  "Apna AI and Link Inspector (prototype)"
lib=$p/usr/lib/python3/dist-packages
mkdir -p "$lib" "$p"/usr/{bin,share/applications}
(cd "$repo" && for d in ai/apna_ai cybersecurity/link-inspector/apna_link web/apna_web; do
  (cd "$(dirname "$d")" && find "$(basename "$d")" -type f ! -path '*/__pycache__/*' -exec cp --parents {} "$lib/" \;)
done)
install -m 755 "$repo/os/config/apna-dashboard.sh" "$p/usr/bin/apna-dashboard"
cp "$repo/os/config/apna-dashboard.desktop" "$p/usr/share/applications/"

for name in apna-desktop-theme apna-dashboard; do
  chmod -R u=rwX,go=rX "$tmp/$name"
  dpkg-deb --root-owner-group --build "$tmp/$name" "$out/${name}_${version}_all.deb"
done
