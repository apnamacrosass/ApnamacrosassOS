#!/usr/bin/env bash
# Stage 1: download Ubuntu packages into a base system folder. Slow, but its result is reused.
# Usage: sudo os/build-base.sh WORK_DIR
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
work=${1:?Usage: build-base.sh WORK_DIR}
suite=resolute
mirror=${APNA_MIRROR:-http://archive.ubuntu.com/ubuntu}
mkdir -p "$work"
if [ -e "$work/base" ] || [ -e "$work/base.part" ]; then
  echo "Remove $work/base and $work/base.part first." >&2
  exit 1
fi
packages=$(sed 's/#.*//' "$here/config/packages.txt" | tr -s '\n ' ',,' | sed 's/^,//; s/,$//')
# Falkon's install script expects this folder but no package creates it (seen in 25.12.3-0ubuntu1).
mmdebstrap --mode=root --variant=apt --architectures=amd64 --format=directory \
  --keyring=/usr/share/keyrings/ubuntu-archive-keyring.gpg \
  --components=main,universe --include="$packages" \
  --aptopt='APT::Install-Recommends "false"' \
  --aptopt='Acquire::Retries "3"' \
  --essential-hook='mkdir -p "$1/usr/share/qt5"' \
  --dpkgopt='path-exclude=/usr/share/doc/*' --dpkgopt='path-include=/usr/share/doc/*/copyright' \
  "$suite" "$work/base.part" \
  "deb $mirror $suite main universe" \
  "deb $mirror $suite-updates main universe" \
  "deb http://security.ubuntu.com/ubuntu $suite-security main universe"
mv "$work/base.part" "$work/base"
