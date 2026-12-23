"""Write docs/rules.js from the Link Inspector's rules, so the website uses the same lists."""

import json
from pathlib import Path

from apna_link import analyze as a

OUT = Path(__file__).parent.parent / "docs" / "rules.js"


def render() -> str:
    rules = {
        "SUFFIX2": sorted(a._SUFFIX2),
        "BRANDS": {name: sorted(sites) for name, sites in a.BRANDS.items()},
        "SHORTENERS": sorted(a.SHORTENERS),
        "BAIT": sorted(a._BAIT),
        "CONFUSABLE": {chr(k): v for k, v in a._CONFUSABLE.items()},
    }
    lines = [f"export const {k} = {json.dumps(v, ensure_ascii=False)};" for k, v in rules.items()]
    return "// Made by scripts/build_web_rules.py. Do not edit.\n" + "\n".join(lines) + "\n"


if __name__ == "__main__":
    OUT.write_text(render(), "utf-8")
