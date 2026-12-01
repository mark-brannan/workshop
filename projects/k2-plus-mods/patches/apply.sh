#!/bin/sh
# Re-apply the K2 Plus Klipper patches after a firmware update. Usage: apply.sh [--check]
# --check: dry-run against the live files (reverse, so it passes only while the patches are in place).
# Patched files are listed in printer-notes.md. Restart Klipper after: ssh root@192.168.0.190 /etc/init.d/klipper restart
# then wait ~1 min and check state (key798 can follow a restart).
set -e
cd "$(dirname "$0")"
P=root@192.168.0.190
for f in heaters heater_fan verify_heater; do
  if [ "$1" = "--check" ]; then
    ssh -q -o LogLevel=ERROR $P 'cd / && patch -p1 -R --dry-run' < $f.patch >/dev/null && echo "$f: in place"
  else
    ssh -q -o LogLevel=ERROR $P 'cd / && cp usr/share/klipper/klippy/extras/'$f'.py usr/share/klipper/klippy/extras/'$f'.py.bak-$(date +%Y%m%d) && patch -p1' < $f.patch
  fi
done
