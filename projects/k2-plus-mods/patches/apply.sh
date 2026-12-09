#!/bin/sh
# Re-apply every workshop change to the K2 Plus after a firmware update or factory reset. Usage: apply.sh [--check]
# What it covers, step by step: remote.sh. --check changes nothing and exits 1 if anything is missing.
# Plain apply skips what is in place, keeps a .bak-<date> of each file it edits, and never restarts Klipper:
# ssh root@192.168.0.190 /etc/init.d/klipper restart, then wait ~1 min and check state (key798 can follow a restart).
# PRINTER overrides the ssh target; ROOT runs against a test tree on the printer instead of /.
set -e
cd "$(dirname "$0")"
P=${PRINTER:-root@192.168.0.190}
tar -cf - ./*.patch remote.sh -C .. chamber_soak.cfg bed_view.cfg wipe_tube_brush.cfg |
  ssh -q -o LogLevel=ERROR "$P" "rm -rf /tmp/wsapply && mkdir /tmp/wsapply && cd /tmp/wsapply && tar -xf - && ROOT='${ROOT:-}' sh remote.sh $1"
