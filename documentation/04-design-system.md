# 04 — UI/UX Design System: "Apna Graphite"

Status: design draft v0.1 · Machine-readable values: [`branding/tokens.json`](../branding/tokens.json)

## 1. Brand idea

**Calm, capable, protective.** A dark graphite surface that feels quiet and professional, with deep emerald as the
single accent for focus, safety and "go". Security states use clear, accessible signal colours. No imitation of
Windows, macOS or Ubuntu shapes, icons, sounds or names.

**Logo direction (to be designed, not yet drawn):** a geometric monogram "A" formed by two converging strokes with an
open gap at the apex, suggesting a shield and a path. Works at 16 px as a solid glyph.

## 2. Colour tokens

### Neutrals (graphite)
| Token | Hex | Use |
|---|---|---|
| `graphite-950` | `#0B0E0D` | Deepest background, boot screen |
| `graphite-900` | `#121614` | App background |
| `graphite-800` | `#1A1F1D` | Surface (cards, panels) |
| `graphite-700` | `#242A27` | Raised surface, hover |
| `graphite-600` | `#323A36` | Decorative dividers only (1.56:1, too faint for controls) |
| `graphite-400` | `#6B756F` | Disabled text, input borders (not for readable text) |
| `graphite-200` | `#B8C1BB` | Secondary text, placeholders |
| `graphite-50`  | `#EEF2EF` | Primary text on dark |

### Accent (emerald)
| Token | Hex | Use |
|---|---|---|
| `emerald-700` | `#0B6B4F` | Pressed |
| `emerald-600` | `#0C7F5C` | Primary button fill (white text) |
| `emerald-500` | `#14A876` | Focus ring, active indicator |
| `emerald-400` | `#2FC48E` | Links / accent text on dark |
| `emerald-100` | `#CFF5E6` | Accent on light theme backgrounds |

### Signal
| Token | Hex | Meaning |
|---|---|---|
| `signal-critical` | `#F0524F` | Critical alert, destructive action |
| `signal-warning` | `#F2B33D` | Warning, needs attention |
| `signal-info` | `#4AA8F0` | Information |
| `signal-safe` | `#2FC48E` | Verified safe (paired with an icon, never colour alone) |
| `signal-hypothesis` | `#B48CF2` | Investigation hypothesis (unconfirmed) |

A **light theme** mirrors these with graphite-50 surfaces and emerald-700 accent. All text/background pairs must be
checked to WCAG 2.2 AA (4.5:1 body, 3:1 large text and UI). Contrast check is a CI step (see 12).

## 3. Typography
- **UI:** Inter (OFL) — fallback Noto Sans. **Indic scripts:** Noto Sans Devanagari and other Noto families (OFL).
- **Mono:** JetBrains Mono (OFL).
- Scale (px): 12 caption · 14 body · 16 body-large · 20 title-s · 24 title · 32 headline · 44 display. Line height 1.4 body, 1.2 headings.

## 4. Spacing, shape, elevation, motion
- Spacing on a 4 px grid: 4, 8, 12, 16, 24, 32, 48.
- Radius: 6 controls, 10 cards, 16 sheets/dialogs, full for pills.
- Elevation by lighter surface + 1 px border (`graphite-600`), soft shadow only on floating elements.
- Motion: 120 ms (micro), 200 ms (panels), 320 ms (page), ease-out standard. Respect "reduce motion".

## 5. Iconography
- Original line icon set, 1.75 px stroke on 24 px grid, rounded joins. Until drawn, use an OSS set with compatible licence
  (e.g., Lucide, ISC) and record it in 13.

## 6. Core components
Button (primary/secondary/ghost/destructive), Icon button, Text field, Search field, Select, Toggle, Checkbox, Radio,
Tabs, Sidebar nav, Card, List row, Data table, Badge, Severity chip, Evidence/Hypothesis tag, Toast, Dialog,
**Approval dialog** (shows exactly what will be sent where; buttons "Send once", "Always for this folder", "Cancel"),
Progress, Empty state, Timeline, Chart tiles.

Implemented once per toolkit from the same tokens:
- Qt/QML: `desktop/ui-kit/Apna/` QML module.
- React: `web/packages/ui/`.
- Flutter: `android/packages/apna_ui/` (shared with Windows/macOS Flutter apps).

## 7. Screen specifications (wireframe level)

| Screen | Layout essentials |
|---|---|
| **Boot / splash** | graphite-950, centred monogram, thin emerald progress arc; no text except errors |
| **Login (SDDM)** | Blurred wallpaper, left-aligned clock, centred user tile, password field, session/accessibility/keyboard menu bottom-right |
| **Desktop home** | Floating dock bottom centre; top bar with launcher button, workspace indicator, system tray, clock; AI quick-ask (Meta+Space) |
| **Launcher** | Full-height sheet: search on top (apps, files, settings, "Ask AI"), category rail, app grid, recent files |
| **File manager** | Dolphin with Apna palette; places sidebar, breadcrumb, Shield/AI service-menu actions |
| **AI assistant** | Left: conversations; centre: chat with model badge (Local/Cloud) and privacy indicator; right drawer: attached documents and approvals |
| **Security dashboard** | Header with overall posture; tiles: alerts by severity, endpoint health, updates, network; alert list; case quick-open |
| **System settings** | Sidebar categories incl. AI, Privacy, Shield, Connect; content pane; search |
| **App store** | Featured, categories, app page with permissions/licence/source/verified badge |
| **Mobile app** | Bottom nav: Devices, Security, Files, AI, Settings; pairing flow with code comparison |
| **Enterprise dashboard** | Org switcher, SOC queue, incidents, fleet, intel, reports, audit log |

Mockups are the first Phase 1 design deliverable (Figma or Penpot). Until then these are specs only.

## 8. Voice and content
Plain, short, specific. Security messages state what happened, what it means, what to do. Never alarmist, never certain
without evidence ("Possible phishing", not "Hacker detected").

## Known limitations / open questions
- Hex values are proposals. The key dark-theme pairs were calculated on 2026-12-23 (table below); the full light theme was not.
- Logo and icon set not yet drawn.

## Appendix: calculated contrast ratios (WCAG formula)

| Pair | Ratio | Result |
|---|---|---|
| graphite-50 on graphite-900 | 16.15 | AA body |
| graphite-200 on graphite-900 | 9.89 | AA body |
| graphite-400 on graphite-900 | 3.82 | UI and large text only |
| white on emerald-600 | 4.99 | AA body (first proposal, 4.34, failed and was darkened) |
| white on emerald-700 | 6.50 | AA body |
| emerald-400 on graphite-900 | 8.18 | AA body |
| emerald-500 focus ring on graphite-900 | 5.99 | AA UI |
| critical / warning / info / hypothesis on graphite-800 | 4.79 / 8.98 / 6.48 / 6.34 | AA body |
| emerald-700 on graphite-50 (light theme) | 5.75 | AA body |
