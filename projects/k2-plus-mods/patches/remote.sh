#!/bin/sh
# Runs on the printer (busybox ash), sent there by apply.sh with the patches and cfg files beside it.
# Usage: sh remote.sh [--check]. ROOT prefixes every path, for a test tree; empty on the real printer.
# Each step prints one line: ok (in place), MISSING (--check), applied, or FAILED. Exit 1 on any MISSING or FAILED.
MODE=$1
R=${ROOT:-}
CFG=$R/mnt/UDISK/printer_data/config
D=$(date +%Y%m%d)
bad=0
changed=0
ok() { echo "ok      $1"; }
miss() { echo "MISSING $1"; bad=1; }
did() { echo "applied $1"; changed=1; }
fail() { echo "FAILED  $1"; bad=1; }
backup() { [ -e "$1.bak-$D" ] || cp "$1" "$1.bak-$D"; }

# A diff against the factory file in /rom, applied from / (patch file names are relative to /).
patchstep() {
  name=$1
  file=$R/$(sed -n '1s/^--- a\///p' "$name.patch")
  if (cd "$R/" && patch -p1 -R --dry-run) < "$name.patch" >/dev/null 2>&1; then ok "$name"
  elif [ "$MODE" = --check ]; then miss "$name"
  elif (cd "$R/" && patch -p1 --dry-run) < "$name.patch" >/dev/null 2>&1; then
    backup "$file" && (cd "$R/" && patch -p1 >/dev/null) < "$name.patch" && did "$name"
  else fail "$name: $file differs from the factory file the patch was made against; merge by hand"
  fi
}

# A whole file of ours, copied as is.
copystep() {
  if cmp -s "$1" "$CFG/$1"; then ok "$1"
  elif [ "$MODE" = --check ]; then miss "$1"
  else [ -e "$CFG/$1" ] && backup "$CFG/$1"; cp "$1" "$CFG/$1" && did "$1"
  fi
}

# Klipper's own Python, then the stock config files a firmware update resets.
for p in heaters heater_fan verify_heater gcode_macro sensorless; do patchstep $p; done
copystep chamber_soak.cfg
copystep bed_view.cfg
copystep wipe_tube_brush.cfg

# printer.cfg: edited in place, never patched, because SAVE_CONFIG rewrites its tail.
PC=$CFG/printer.cfg
for inc in chamber_soak.cfg bed_view.cfg wipe_tube_brush.cfg; do
  if grep -qx "\[include $inc\]" "$PC"; then ok "printer.cfg include $inc"
  elif [ "$MODE" = --check ]; then miss "printer.cfg include $inc"
  elif grep -qx '\[include motor_control.cfg\]' "$PC"; then
    backup "$PC"
    last=$(grep -x '\[include [a-z_]*\.cfg\]' "$PC" | grep -v -x -e '\[include chamber_soak.cfg\]' -e '\[include bed_view.cfg\]' -e '\[include wipe_tube_brush.cfg\]' | tail -1)
    [ "$inc" = bed_view.cfg ] && grep -qx '\[include chamber_soak.cfg\]' "$PC" && last='[include chamber_soak.cfg]'
    [ "$inc" = wipe_tube_brush.cfg ] && grep -qx '\[include bed_view.cfg\]' "$PC" && last='[include bed_view.cfg]'
    awk -v a="$last" -v n="[include $inc]" '{ print } $0 == a { print n }' "$PC" > "$PC.new" &&
      mv "$PC.new" "$PC" && did "printer.cfg include $inc"
  else fail "printer.cfg include $inc: no [include motor_control.cfg] to follow"
  fi
done
gain() { sed -n '/^\[verify_heater heater_bed\]/,/^\[/p' "$PC" | grep '^check_gain_time:'; }
if gain | grep -qx 'check_gain_time: 240'; then ok "printer.cfg bed check_gain_time 240"
elif [ "$MODE" = --check ]; then miss "printer.cfg bed check_gain_time 240 (now: $(gain))"
elif gain >/dev/null; then
  backup "$PC"
  sed -i '/^\[verify_heater heater_bed\]/,/^\[/s/^check_gain_time:.*/check_gain_time: 240/' "$PC" && did "printer.cfg bed check_gain_time 240"
else fail "printer.cfg: no check_gain_time under [verify_heater heater_bed]"
fi

# SSH by key only. Refuses to turn passwords off with no key in place, so it cannot lock us out.
pw() { uci -c "$R/etc/config" -q get "dropbear.@dropbear[0].$1"; }
if [ "$(pw PasswordAuth)" = off ] && [ "$(pw RootPasswordAuth)" = off ]; then ok "dropbear key-only"
elif [ "$MODE" = --check ]; then miss "dropbear key-only"
elif [ -s "$R/etc/dropbear/authorized_keys" ]; then
  backup "$R/etc/config/dropbear"
  uci -c "$R/etc/config" set 'dropbear.@dropbear[0].PasswordAuth=off'
  uci -c "$R/etc/config" set 'dropbear.@dropbear[0].RootPasswordAuth=off'
  uci -c "$R/etc/config" commit dropbear
  [ -z "$R" ] && /etc/init.d/dropbear restart
  did "dropbear key-only (check key login from a second terminal before closing this one)"
else fail "dropbear: no /etc/dropbear/authorized_keys, password login left on"
fi

# adbd off, and off at boot.
if ! ls "$R/etc/rc.d" | grep -q adbd && ! { [ -z "$R" ] && pidof adbd >/dev/null; }; then ok "adbd off"
elif [ "$MODE" = --check ]; then miss "adbd off"
else
  [ -z "$R" ] && /etc/init.d/adbd stop
  rm -f "$R"/etc/rc.d/*adbd
  did "adbd off"
fi

[ $changed = 1 ] && echo "Changed. Restart Klipper when no job is running (heaters go off): /etc/init.d/klipper restart"
exit $bad
