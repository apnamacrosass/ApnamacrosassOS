#!/bin/sh
# Start Apna for this login session and open it. Starting it again opens a fresh private link.
systemctl --user stop apna-dashboard.service 2>/dev/null
exec systemd-run --user --quiet --collect --unit=apna-dashboard \
  -E DISPLAY -E WAYLAND_DISPLAY -E XDG_CURRENT_DESKTOP -E LANG \
  python3 -m apna_web.app --open "$@"
