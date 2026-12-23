# desktop

**Status: Prototype (alpha).** The theme is used by the live ISO. The shared QML ui-kit is design only.

| Part | Folder | Installed as |
|---|---|---|
| Colours, generated from [branding/tokens.json](../branding/tokens.json) | `make_colors.py` | `ApnaGraphite.colors` |
| Desktop layout and splash screen | `look-and-feel/` | Plasma global theme `org.apna.graphite` |
| Login screen | `sddm/apna` | SDDM theme |
| Boot screen | `plymouth/apna` | Plymouth theme |
| Wallpaper | `wallpaper/apna.svg` | Wallpaper "Apna Graphite" |

`os/build-debs.sh` turns these into the package `apna-desktop-theme`.
Window frames, widgets and icons still come from KDE's Breeze.

Specification: [04-design-system.md](../documentation/04-design-system.md)
