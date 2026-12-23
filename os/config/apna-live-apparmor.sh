#!/bin/sh
# Load only the AppArmor profiles that let a named program build its own sandbox.
# usr.bin.falkon does this too, but is not marked "unconfined", so it is named here.
set -eu
cd /etc/apparmor.d
grep -l --directories=skip 'flags=.*unconfined' ./* |
  xargs apparmor_parser --replace --skip-cache unprivileged_userns usr.bin.falkon
