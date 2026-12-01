# K2 Plus mods

Rollout plan for firmware and macro mods on the Creality K2 Plus (firmware 1.1.7.0).
Already done: root over SSH with key login (`ssh root@192.168.0.190`), fork of
[Rcpilot33/k2-improvements](https://github.com/Rcpilot33/k2-improvements) cloned to
`~/k2-improvements` with `upstream` pointing at Rcpilot33.

Every step: snapshot first, show the diff with a plain-English line per change,
apply on the user's yes, check, record the result here.

Machine facts (fan map, tach channels, addresses): [printer-notes.md](printer-notes.md).

## Steps

| # | Step | Check it worked | Undo | Door |
|---|---|---|---|---|
| 0 | Wait for the print to finish | `shop printer` shows idle | — | — |
| 1 | Snapshot `/mnt/UDISK/printer_data/config` to `~/k2-backups/<date>.tar.gz` on the Mac | tarball lists `printer.cfg` | — | — |
| 2 | Lock down access: user changes the root password (`passwd` on the printer); decide on adbd (port 5037) | password login refused with the old default; `nc -z 192.168.0.190 5037` | `passwd` again; re-enable adbd | two-way |
| 3 | Own START_PRINT for ASA/ABS: OrcaSlicer passes material and chamber target, printer heat-soaks the chamber before printing | dry start with ASA profile waits for chamber target, then prints | restore `gcode_macro` files from step 1 tarball, `FIRMWARE_RESTART` | two-way |
| 4 | KAMP: adaptive mesh and purge where the part sits | mesh covers only the part area in Fluidd | restore from snapshot | two-way |
| 5 | Pressure advance and input shaper per material, fills the calibration table in `AGENTS.md` | values written to the table with source | — (measure only) | two-way |
| 6 | Moonraker into Home Assistant | printer entities show in HA | remove the integration | two-way |
| 7 | Full Rcpilot33 install, then the Cartographer probe | — | factory reset | **one-way: needs a factory reset, 1.1.7.0 untested upstream. Stop and confer.** |

## Access: getting into the printer

The printer is `root@192.168.0.190`. SSH takes keys only (password login off since 2026-11-30); adbd is off.
The root password is for the touchscreen or a console, not SSH. It is in sops, in `~/home-automation/printer.sops.yaml`
under `k2plus_root_password`. Read it: `cd ~/home-automation && sops -d --extract '["k2plus_root_password"]' printer.sops.yaml`.
Change it: `ssh -t root@192.168.0.190 passwd`, then `cd ~/home-automation && sops printer.sops.yaml`, edit the line, commit.
A second printer gets its own key in that file (`<name>_root_password`).

**Add a box (laptop, Mac mini, a Pi).** A new box cannot add itself; a box that already has a key does it.

1. On the new box, make a key and print its public half: `ssh-keygen -t ed25519 && cat ~/.ssh/id_ed25519.pub`
2. On a box that already works (the WSL box or the Mac), append that one line:
   `ssh root@192.168.0.190 'echo "ssh-ed25519 AAAA... name" >> /etc/dropbear/authorized_keys'`
3. On the new box: `ssh root@192.168.0.190 true`. No password prompt and no error means it worked.

Keys today (2): the Mac and the WSL box. Boxes not yet added (owner, 2026-11-30, no way in right now): the other Mac mini, the laptop, the Home Assistant Pi.

**Lost every key.** Password SSH is off, so there is no way in over the network. Undo needs the touchscreen's own
root shell or a console, which is untried here. Keep one box with a key.

**After a firmware update,** check: `patches/apply.sh --check` (Klipper patches), `grep Auth /etc/config/dropbear`
on the printer (both `off`), `nc -z 192.168.0.190 5037` (should be refused). The update of 18 Nov reset the stock config files.

## Klipper patches

Three patched files on the printer (`heaters.py` bed-first rule off, `heater_fan.py` live `SET_PTC_FAN_SPEED`,
`verify_heater.py` chamber re-arm), kept as diffs against `/rom` in `patches/`. A firmware update overwrites them:
`patches/apply.sh --check` says whether they are in place, `patches/apply.sh` re-applies, then restart Klipper.
The macro and cfg edits (`gcode_macro.cfg`, `sensorless.cfg`, `chamber_soak.cfg`, `bed_view.cfg`) are not in this set.

## Step 3 settings

| Material | Chamber target | Soak cap | Source |
|---|---|---|---|
| ASA | 50 °C | 45 min | Creality's K2 Plus default profile (generic ABS and ASA: chamber 50); 16 Nov cold start reached 50 °C after 39 min of chamber heating in a 12 °C room |
| ABS | 50 °C | 45 min | same |
| PETG, PLA | no soak | — | stock behaviour |

Reference only: `macros/start_print` in Rcpilot33/k2-improvements. No full install before step 7.

## Log

- 2026-11-12: plan written; step 0 pending.
- 2026-11-12 18:55: step 0 done (printer idle). Step 1 blocked: key login refused, `ssh-copy-id` unfinished.
- 2026-11-12 18:58: step 1 done over Moonraker's file API, no SSH: `~/k2-backups/2026-11-12-1858-config.tar.gz`, 12 files.
- 2026-11-12 19:05: key login works. SSH snapshot `~/k2-backups/2026-11-12-1905-ssh-printer_data.tar.gz` (config, database, /etc/dropbear, /etc/config).
- 2026-11-12 19:06: step 2 found password SSH on for root, adbd listening on 0.0.0.0:5037.
- 2026-11-12 19:10: printer accepts 2 keys (this Mac, WSL box), not all machines; password SSH stays on until it does.
- 2026-11-12 19:35: step 3 applied (`chamber_soak.cfg`, include in printer.cfg, 2 calls in START_PRINT); Klipper ready; PLA no-op ok.
- 2026-11-12 19:56: ASA test stopped (e-stop, restart) for a PETG print. In 24 min the bed went 63→~89 °C at full power and never reached 100; chamber heater target 55, power 0%. Cause unknown: firmware gating or a heater fault. Test the chamber heater alone next.
- 2026-11-14 23:00: heaters tested one at a time, room ~15 °C, 100% power throughout (`out/2026-11-14-heater-alone.csv`). Chamber heater alone, target 55: 15.2→31.0 °C in 20 min, ~0.6 °C/min at the end. Bed alone, target 100: 17→88.8 °C in 30 min, ~1.2 °C/min at the end; extrapolated plateau near 109 °C (guess). With the bed at 88 °C and the chamber heater off, the chamber fell 35→29 °C. Both heaters draw power when alone; the 12 Nov 0% was with the bed also at full power. Door and lid closed (user, after the run); rear vents and the external fume fan unknown. Workshop unheated. Klipper logs on the printer (25 Sep, 10–14 Nov) show no heater fault; only 3 shutdowns, 12 Nov e-stop likely. Soak at 55 °C / 15 min is unreachable as set.
- 2026-11-15 12:13: rerun with both rear vents closed (user), door and lid assumed closed, room ~16 °C (`out/2026-11-15-vents-closed.csv`, graph `out/2026-11-15-vents-closed.png`, script `plot_heat.py`). Chamber heater alone, 20 min: 16.1→31.4 °C (14 Nov: 15.2→31.0). Bed alone, 30 min: 18.1→91.7 °C (14 Nov: 17→88.8). Closing the vents is worth ~3 °C on the bed at 30 min and almost nothing on the chamber. ABS (bed 100 + chamber 55 together, bed starting at 92 °C): both targets reached and held in 35 min. The chamber heater stayed at 0% for the first 8 min until bed power fell below ~97%, which explains the 12 Nov 0%. Then chamber 30→55 °C in 27 min, with the rear exhaust fan at 100% from 35 °C up. Cool-down with heaters off, 45 min: bed 100→42 °C, chamber 55→30 °C. Time to ABS temps from a cold printer: not measured (guess ~65 min: 30 min bed, then 35).
- 2026-11-16 16:24: soak cap 15→40 min applied (snapshot `~/k2-backups/2026-11-16-1624-config.tar.gz`, 20 files; Klipper ready; PLA no-op ok). Probe on the idle printer at 13 °C: `M141 S55` sets the rear fan target to 0 and its speed stays 0, so the stock path holds that fan off; the 14 and 15 Nov tests set the heater with `SET_HEATER_TEMPERATURE` and bypassed it, which is why the fan ran at 100% then. No fan override added. Vents: closed for heat-up and printing, open to purge afterwards (user). With the vents closed the rear fan recirculates rather than exhausts. Bed fault margin: `verify_heater heater_bed` wants 1 °C per 120 s while more than 10 °C below target; measured 2.0–2.5 at 80–90 °C, curve fit 0.8–1.1 at 100 °C and 0.35–0.6 at 105 °C, plateau 108.5–110.5 °C in a 15–16 °C room. A 100 °C bed target clears it; 105–110 °C would fault with nothing broken. No bed cap in the macro: START_PRINT sets the bed in four places, so the slicer profile holds the limit. Next: cold-start ABS dry run through START_PRINT, vents closed, no filament.
- 2026-11-16 16:44: cold-start ABS dry run through the soak macros (`out/2026-11-16-cold-abs.csv`): `CHAMBER_PREHEAT`, `M140 S100`, `CHAMBER_SOAK`, no motion, nozzle cold, both rear vents closed (user), room ~12 °C and likely humid (user). Bed 13→90 °C in 36 min, 99.5 °C at 53 min; slowest gain below 90 °C was 1.5 °C per 120 s against the 1 °C fault line; no fault. Chamber heater held at 0% for 49 min, until the bed reached 98 °C; chamber air had drifted 13→27 °C by then. Then 40 °C at 64 min, 45 at 74, 50 at 88. The 40 min cap hit at 50.2 °C, still rising 0.33 °C/min. Rear fan stayed at 0 throughout under `M141`, to 50 °C. So in a 12 °C room: 50 °C chamber takes ~90 min from cold; 55 °C was not reached.
- 2026-11-16 18:07: the logging script's retry re-sent the soak commands when Moonraker returned 504 on the long call, so a second soak queued behind the first and blocked the heaters-off commands. Heaters stayed on ~10 min past the end. Two restart requests timed out; an emergency stop over Moonraker cleared it, Klipper came back ready, heaters off, printer cooling. Lesson: never retry a non-idempotent gcode call, and a queued gcode cannot turn heaters off while a macro is waiting; only a restart or emergency stop can.
- 2026-11-16 19:00: soak default 55→50 °C, cap 40→45 min. Sources (read by a research sub-agent, not re-read): OrcaSlicer's Creality K2 Plus filament profiles set chamber 50 for generic ABS and ASA, 60 for CR-ABS, 50 for PC, PAHT-CF, PPA-CF and PPS-CF, bed 110 for PC and 105 for PPS-CF; printer limits nozzle 350, bed 120, chamber 60; Creality's chamber guide says the chamber may miss its target below 15 °C on 110 V mains (https://wiki.creality.com/en/k2-flagship-series/k2-pro-k2-plus-chamber-temp). Polymaker and Bambu ask only for an enclosure for ABS and ASA; active heat is optional.
- 2026-11-16 18:31: ABS full-load test, no filament, no motion (`out/2026-11-16-abs-hold.csv`, graph `out/2026-11-16-abs-hold.png`, script `plot_abs_hold.py`). Warm start (bed 64, chamber 35 °C), room ~12 °C, vents closed (user). Soak through the macros at the new 50 °C / 45 min: bed 100 °C at 25 min, chamber heater released at 21 min, soak reported reached (49.1 °C) at 44 min, 23 min into its clock. Then 60 min hold with nozzle 260 °C and part fan 30% added: bed 99.8–100.2 °C at 72% mean power, chamber 49.6–52.0 °C with its heater on 26% of the time, nozzle 259.0–260.9 °C at 45%, rear fan 0 throughout. Nozzle 53→260 °C in under 2 min with the other heaters drawing. Printer's Klipper log for the day (rotated, 16 Nov only): no heater fault; the one shutdown is the 18:15 emergency stop. Result: the printer holds ABS temperatures under full heater load with margin on all three heaters. Not covered: a cold-start pass of the 45 min cap (projected ~9 min margin from the 16:44 run), real extrusion, and print quality.
- 2026-11-16 21:15: first real ABS print through START_PRINT's soak: `rope_thimble` (2.8 g, 10 mm tall), an older ASA file with the bed set 105 -> 100 and `MATERIAL=` and `CHAMBER_TEMP=50` added to START_PRINT. Started right after a 60 min 260 C nozzle hold (19:15-20:15; another session's test, vents unchanged since before it). ASA from CFS T1C first (`T2`; `T0` is T1A): its soak stalled near 45 C for ~30 min at full heater power, then reached 49.1 C at 20:56 with nothing changed (cause unknown); then the T1C feed failed three times with `key835` "extrude error, maybe it's blocked at the connections" (box 1, slot C), resume included; cancelled. ABS from T1D (`T3`), chamber already 52 C: soak passed at once, printed 10.9 min, completed, no errors. T1C feed path: not yet checked by hand. Print quality: not yet seen.
- 2026-11-16 23:50: first real ABS print, from a warm printer straight after the soak; looks fine on a quick look (user). ASA not tried: CFS issue (user). Mains is 110 V; 240 V split phase is available in the shop (user). A plug-in power meter is on the printer (user). The old failure, from before this project: ABS and ASA prints refused to start after a long heat-up with an abnormal-heating error on the bed or chamber, code possibly CB2565 (user, from memory). Read on the printer: `verify_heater.py` raises `key565` for "Heater heater_bed not heating at expected rate" (`key559` chamber heater, `key564` nozzle, `key558` other); `heaters.py` raises `key519` when the chamber heater's fan reads 0. Creality's own logs show codes as two letters plus a number (`FR2836` beside `error_code: 2836`), and 2111 sits beside `key111` (extrude below minimum temperature), so the number looks like 2000 + key (inference, two examples). CB2565 would then be the bed's heating-rate fault, the one the 16 Nov fault-line entry describes. Not confirmed from history: the retained Creality logs (`/mnt/UDISK/creality/userdata/log`, master and display server, from 17 Sep) hold no 2565, 2559, 2558 or 2564. `key559` in `master-server.log` is a filament-usage record in a different numbering, not a fault. Other codes seen there: 2836 (most), 2835, 2837, 2849, 2789, 528, 109, 2111, unexamined.
- 2026-11-17 00:10: bed rate check widened on the user's yes: `[verify_heater heater_bed] check_gain_time` 120→240 in `printer.cfg` (snapshot `~/k2-backups/2026-11-17-0010-config.tar.gz`, 24 files; Klipper ready; Moonraker reports 240.0). Undo: set it back to 120 and restart. `idle_timeout` is 99999999 s, so nothing turns the heaters off unattended. Meter at the wall (user): 123.8 V; 127 W mid-print, 26–29 W just after the print stopped.
- 2026-11-12 19:35: camera not readable by the agent: no snapshot URL, Fluidd camera tile black.
- 2026-11-28: saved bed mesh read over Moonraker during an ASA-CF job, bed 90 °C, 9 x 9 over 340 mm: 0.487 mm high to low, 0.454 mm with tilt removed, 0.24 mm in the centre 170 mm square; front and back edges high, a band across the middle low. Bed heating rate from `out/2026-11-16-cold-abs.csv` at 100% power: 3.7 °C/min at 22–41 °C, 0.9 at 85–89 °C; wall watts during bed heating not yet read. Order (user): wall-watt reading and a bed screw test, then the heater-fan box reprint, then the Cartographer (V4 AIO, USB and CAN, owned). A replacement bed is its own task, not tied to the Cartographer.
- 2026-11-28, late in the same ASA-CF job: wall meter 316, 375, 345 W (user). Moonraker's last 5 min then: bed 90 °C at 0.55 mean power (0.4–0.7), chamber heater on at 0.3 for 289 s, nozzle 270 °C at 0.33, part fan 27%. One reading, two unknown heaters: bed and chamber wattage not separable from it.
- 2026-11-28 21:37–21:43: heaters stepped one at a time after the job, wall meter read by the user, vents open, part fan 55%, 123.8 V at the wall on 17 Nov. All off: 33.5 W. Bed alone at 100%: 260 W, so the bed heater makes about 226 W, against 800 W rated; about 68 Ω, which is an 800 W element at 230 V. Chamber heater alone: the printer reported it on at 50% from 21:39:20 and 100% from 21:40:22, the meter stayed at 26 W for at least two minutes, then jumped to 381 W, so about 355 W at switch-on; the delay is unexplained. Earlier readings the same evening with both on: 470 W (bed 0.60, chamber 1.00) and 452 W (bed 0.70, chamber 1.00), which put the running chamber heater at 260–300 W. Heat hold targets restored after (bed 90, chamber 50). Unread: which terminals of the bed's relay board this unit's bed wires land on (the board is reported to have N, 110B and 220B).
- 2026-11-29: why the chamber heater waits for the bed, read on the printer: stock `/usr/share/klipper/klippy/extras/heaters.py` (identical to the `/rom` copy), `ControlBangBang.temperature_update`, sets the chamber heater's power to 0 whenever `heater_bed_state == 1` (bed heating); its comment says the bed comes first and the chamber heater starts once the bed is done. Creality's rule; the reason given is priority, and a power budget for an 800 W bed beside the chamber heater is a guess. On this unit the bed makes 226 W, so both at once is about 615 W at the wall (33.5 idle + 226 + 355). In the 16 Nov cold start that rule held the chamber heater at 0 for 49 min of an ~88 min heat-up. Heat-up time for ASA and ABS is the owner's biggest pain point (owner, 2026-11-29).
- 2026-11-29 01:20: bed-first rule patched out on the owner's yes: `heaters.py` line 280 `if is_chamber_heater and heater_bed_state == 1:` → `if False and ...` (snapshot `~/k2-backups/2026-11-29-0120-config.tar.gz` on the WSL box, 30 files). Undo: copy the file back from `/rom/usr/share/klipper/klippy/extras/heaters.py`, restart Klipper; a firmware update likely restores it. After `/etc/init.d/klipper restart` the first gcode failed `key798` (motor connection); a `FIRMWARE_RESTART` cleared it.
- 2026-11-29 01:24–02:38: cold-start soak with the patch (`out/2026-11-29-patched-heatup.csv`, chamber-heater sensor): bed 19→90 °C (target 90, not 100), chamber 15→49.4 °C, epoxy plate, vents closing during the run (owner), both heaters at 100% from the start. Soak PASS at 74 min, then the heater-fan-mount box (ASA-CF, spool) started. Against the 16 Nov cold start (bed target 100, room ~12 °C, so not like for like): bed 90 at 30.7 min (35.2), chamber 40 at 33.8 (64.6), 45 at 45.5 (75.1), 48 at 63.8 (83.8). About 30 min saved to 45 °C. The last few degrees are now the slow part: chamber heater at 100% from 45.5 to 74 min for 45→49.4 °C with the bed already holding at ~0.6 power, so the chamber heater against chamber losses sets the pace, not the bed.
- 2026-11-30: the three Python patches saved as `patches/*.patch` with `apply.sh`; `--check` found all three in place. Config snapshot `~/k2-backups/2026-11-30-1957-config.tar.gz`.
- 2026-11-30 20:05: step 2 applied on the owner's order, minus the root password (the owner's `passwd`, not done). `/etc/config/dropbear` `PasswordAuth` and `RootPasswordAuth` set to off (original `dropbear.bak-20261130` beside it), dropbear restarted; key login re-checked from a second connection. adbd stopped and disabled at boot; port 5037 refused, Moonraker 7125 still up. Undo: over a key session restore the dropbear backup and restart it; `/etc/init.d/adbd enable && /etc/init.d/adbd start`. A firmware update may reset both: re-check.
