#!/usr/bin/env bash
# Set up a private Python environment inside this folder and start Apna. Nothing is installed system-wide.
# Usage: scripts/start.sh [--demo] [--port 8800] [--blocklist file.txt]
set -euo pipefail
cd "$(dirname "$0")/.."
if ! python3 -c 'import sys; sys.exit(sys.version_info < (3, 12))'; then
  echo "Python 3.12 or newer is needed." >&2
  exit 1
fi
if [ ! -x .venv/bin/apna ]; then
  python3 -m venv .venv
  .venv/bin/pip install --quiet -e cybersecurity/link-inspector -e ai -e web
fi
exec .venv/bin/apna "$@"
