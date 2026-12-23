"""Command line: apna-link URL [--online] [--blocklist FILE] [--qr OUT.svg]"""

import argparse
import json
import sys
from pathlib import Path

from .inspector import Inspector
from .reputation import Blocklist


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="apna-link", description="Check a link before you open it.")
    ap.add_argument("url")
    ap.add_argument("--online", action="store_true", help="contact the site and follow redirects")
    ap.add_argument("--blocklist", type=Path)
    ap.add_argument("--qr", type=Path, metavar="OUT.svg")
    args = ap.parse_args(argv)
    inspector = Inspector(Blocklist.from_file(args.blocklist) if args.blocklist else None)
    if args.qr:
        report, svg = inspector.qr_svg(args.url)
        if svg:
            args.qr.write_text(svg, "utf-8")
        else:
            print("QR code refused.", file=sys.stderr)
    else:
        report = inspector.inspect(args.url, online=args.online)
    print(json.dumps(report.to_dict(), indent=2, ensure_ascii=False))
    return 0 if report.verdict == "no_known_issues" else 1


if __name__ == "__main__":
    raise SystemExit(main())
