"""Create the KDE colour scheme from branding/tokens.json, so colours are defined only once."""

import json
import sys
from pathlib import Path

tokens = json.loads((Path(__file__).parent.parent / "branding/tokens.json").read_text())["color"]
g, e, s = tokens["graphite"], tokens["emerald"], tokens["signal"]


def rgb(value: str) -> str:
    return ",".join(str(int(value[i : i + 2], 16)) for i in (1, 3, 5))


def section(name: str, background: str, alternate: str, text: str = g["50"], muted: str = g["200"]) -> str:
    keys = {
        "BackgroundNormal": background,
        "BackgroundAlternate": alternate,
        "ForegroundNormal": text,
        "ForegroundInactive": muted,
        "ForegroundActive": e["400"],
        "ForegroundLink": e["400"],
        "ForegroundVisited": s["hypothesis"],
        "ForegroundNegative": s["critical"],
        "ForegroundNeutral": s["warning"],
        "ForegroundPositive": s["safe"],
        "DecorationFocus": e["500"],
        "DecorationHover": e["500"],
    }
    if name == "Selection":  # text on the accent colour must stay readable
        keys |= {k: g["50"] for k in keys if k.startswith("Foreground")}
    return f"[Colors:{name}]\n" + "".join(f"{k}={rgb(v)}\n" for k, v in keys.items())


parts = [
    section("Window", g["900"], g["800"]),
    section("View", g["800"], g["700"]),
    section("Button", g["700"], g["600"]),
    section("Selection", e["600"], e["700"]),
    section("Tooltip", g["700"], g["800"]),
    section("Complementary", g["950"], g["900"]),
    section("Header", g["900"], g["800"]),
    "[General]\nColorScheme=ApnaGraphite\nName=Apna Graphite\n",
    "[WM]\n"
    f"activeBackground={rgb(g['900'])}\nactiveForeground={rgb(g['50'])}\nactiveBlend={rgb(g['50'])}\n"
    f"inactiveBackground={rgb(g['900'])}\ninactiveForeground={rgb(g['200'])}\ninactiveBlend={rgb(g['200'])}\n",
]
sys.stdout.write("\n".join(parts))
