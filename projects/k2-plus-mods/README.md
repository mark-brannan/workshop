# K2 Plus mods

Rollout plan for firmware and macro mods on the Creality K2 Plus (firmware 1.1.8.0 since 2026-11-18; 1.1.7.0 when the plan was written).
Already done: root over SSH with key login (`ssh root@192.168.0.190`), fork of
[Rcpilot33/k2-improvements](https://github.com/Rcpilot33/k2-improvements) cloned to
`~/k2-improvements` with `upstream` pointing at Rcpilot33.

Every step: snapshot first, show the diff with a plain-English line per change,
apply on the user's yes, check, record the result here.

Machine facts (fan map, tach channels, addresses): [printer-notes.md](printer-notes.md).
The printer's size and shape (back panel, waste chute, ports): [dimensions/](dimensions/README.md).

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
| 7 | Full Rcpilot33 install, then the Cartographer probe | — | factory reset | **one-way: needs a factory reset. Stop and confer.** Upstream validated 1.1.8.0, this printer's firmware (log, 2026-12-01) |

## Ladder

Step 7 taken a rung at a time: pieces of the Rcpilot33 suite copied in by hand, lowest risk first, each tried and its
result logged below. Destination, the owner's current thinking (2026-12-01): the Cartographer, "Yes, probably"; a mod
is assumed to have a benefit until strong evidence shows it has none, and the doing builds expertise either way.
A factory reset is not counted as a cost (owner, 2026-12-01): rung 1 makes it a re-run.

| Rung | What | Answers, from the log and printer notes | Touches | Undo |
|---|---|---|---|---|
| 1 | One command re-applies every change of ours | 18 Nov update wiped the macro edits; done 2026-12-01: `patches/apply.sh` | repo script | — |
| 2 | Fork brought up to current upstream | the 30 Nov inventory read code a month old | `~/k2-improvements`, the GitHub fork | — |
| 3 | Screw-turn readout (`SCREWS_TILT_CALCULATE`); written, not applied: [Rung 3](#rung-3-screw-turns) | the bed screw test (owner, 28 Nov); 0.45 to 0.84 mm slope | one new Python module, one cfg, one include line | reverse the patch |
| 4 | Mesh saved per bed and chamber temperature; written, not applied: [Rung 4](#rung-4-bed-meshes) | mesh re-probed every start; mesh once taken at 50 °C | our `START_PRINT`, one cfg, one include line | reverse the patch |
| 5 | Guarded restart; written, not applied: [Rung 5](#rung-5-guarded-restart) | `key798` and "motor parameters are initializing" after a restart, 17, 22 (twice) and 29 Nov | `configfile.py`, one new script | reverse the patch |
| 6 | Safe-XY probe module, fast stop; written, not applied: [Rung 6](#rung-6-start-guards) | 16 Nov soak only an emergency stop could end; not the 22 Nov bed gouge | two new Python modules, one cfg, one include line | reverse the patch |
| 7 | Cartographer mounted, wired and flashed beside the stock probe | V4 AIO owned; fit in the published mount unread | toolhead, USB cable | unplug |
| 8 | Core stack with our soak in `custom/overrides.cfg`, then the probe switch | 9 x 9 mesh at 42.5 mm spacing on a bed 0.45 mm out; Home Assistant (step 6) | boot path, root home, Moonraker, Fluidd, six Klipper files | factory reset, then rung 1. **Confer first.** |

### Rung 3: screw turns

[`ladder/rung3-screw-turns.patch`](ladder/rung3-screw-turns.patch), **not on the printer**. It adds `SCREWS_TILT_CALCULATE`,
which probes over the four bed screws and prints the turns each one needs. Run offline on the mesh saved in the 30 Nov snapshot, it prints:

```
Front Left (base) : x=45.0, y=28.0, z=0.30343
Front Right : x=307.0, y=28.0, z=0.33259 : adjust CCW 00:02
Rear Right : x=307.0, y=314.0, z=0.27745 : adjust CW 00:02
Rear Left : x=45.0, y=314.0, z=0.08307 : adjust CW 00:19
```

`00:19` is 19/60 of a turn, 0.22 mm. Levelling those four points would take that mesh from 0.49 to about 0.43 mm high to low
(computed): most of what is left is the bed's own bow, which no screw reaches.

Apply, from this folder, with no job running (the restart turns the heaters off):

```
ssh root@192.168.0.190 'tar -czf - -C /mnt/UDISK/printer_data config' > ~/k2-backups/$(date +%F-%H%M)-config.tar.gz
ssh root@192.168.0.190 'cd / && patch -p1 --dry-run' < ladder/rung3-screw-turns.patch   # three files, no FAILED; else stop
ssh root@192.168.0.190 'cd / && patch -p1' < ladder/rung3-screw-turns.patch
ssh root@192.168.0.190 /etc/init.d/klipper restart   # wait a minute, then check it is ready
```

Undo, the same way:

```
ssh root@192.168.0.190 'cd / && patch -p1 -R && rm mnt/UDISK/printer_data/config/screws_tilt_adjust.cfg usr/share/klipper/klippy/extras/screws_tilt_adjust.py' < ladder/rung3-screw-turns.patch
ssh root@192.168.0.190 /etc/init.d/klipper restart
```

Use:

1. Plate clear (nothing in the macro can see a part), nozzle clean, bed at 90 for 10 minutes or more.
2. `SCREWS_TILT_CALCULATE`. It refuses during a job, homes if it needs to, and ends with the bed 200 mm down. Log the turns below.
3. Turn one screw as told and run it again. If that screw's number grew, the direction is backwards on this bed: turn the other way.
4. After the last turn: `BED_MANUAL_CAL` (stock: its comment says Z max must be recalibrated after the bed is adjusted by hand),
   then `G29 BED_TEMP=90` for a new full mesh. Our `START_PRINT` re-probes only around the part, so the old mesh would stay elsewhere.
   Both end with the heaters off. With rung 4 on, remove each saved mesh too (Rung 4, Use 3), or the next job loads the pre-level one.

If it stays, it goes in `patches/remote.sh`. Until then a firmware update that deletes the cfg but keeps `printer.cfg`,
as on 18 Nov, stops Klipper on the missing include; deleting the `[include screws_tilt_adjust.cfg]` line clears it.

### Rung 4: bed meshes

[`ladder/rung4-bed-meshes.patch`](ladder/rung4-bed-meshes.patch), **not on the printer**. It adds `MESH_IF_NEEDED`, which `START_PRINT`
calls after the soak. The first job at a bed and chamber temperature probes the whole bed and saves the mesh under both, such as `90.0c_50.0c`;
later jobs load it. The soak is unchanged, and the re-probe near the part still runs, now on top of the loaded mesh.

| Start | Today | With rung 4 |
|---|---|---|
| ASA or ABS, first job after a restart or motors off | the firmware levels before the file starts, so before the soak | after the soak: Z homed again, mesh loaded, part area re-probed |
| ASA or ABS, motors still on since the last job | part area re-probed after the soak, on the last full mesh | the same, with Z homed again first, on the mesh for 90 and 50 |
| PETG or PLA, first job after a restart or motors off | the firmware levels at the job's bed temperature | the same, once a mesh is saved |
| PETG or PLA, motors still on since the last job | part area re-probed on the last full mesh | the same, on the mesh for that bed temperature |
| The soak gives up more than 3 °C short | as the ASA rows | nothing new is saved: with a mesh for 90 and 50 already saved, as the ASA rows; with none, as today |

**It makes no start shorter.** The first job at each pair of temperatures takes a full probe longer (1.4 min with the nozzle probe, 17 Nov), and the
first row takes a part-area probe longer every time (124 s for one small part, 30 Nov). Time would be saved only by dropping the re-probe near the part.

Apply, from this folder, with no job running (the restart turns the heaters off):

```
ssh root@192.168.0.190 'tar -czf - -C /mnt/UDISK/printer_data config' > ~/k2-backups/$(date +%F-%H%M)-config.tar.gz
ssh root@192.168.0.190 'cd / && patch -p1 --dry-run' < ladder/rung4-bed-meshes.patch   # three files, no FAILED; else stop
ssh root@192.168.0.190 'cd / && patch -p1' < ladder/rung4-bed-meshes.patch
ssh root@192.168.0.190 /etc/init.d/klipper restart   # wait a minute, then check it is ready
```

Undo, the same way; meshes already saved stay in `printer.cfg`, unused:

```
ssh root@192.168.0.190 'cd / && patch -p1 -R && rm mnt/UDISK/printer_data/config/mesh_if_needed.cfg' < ladder/rung4-bed-meshes.patch
ssh root@192.168.0.190 /etc/init.d/klipper restart
```

Use:

1. Nothing to run by hand. The console says which it did: `Mesh 90.0c_50.0c: none saved, probing the whole bed`, then on later jobs `loading the saved one`.
2. Time one start before and one after from `klippy.log`, same material and same warmth, and log both below.
3. After turning a bed screw or changing the bed, remove each saved mesh, or the old shape comes back everywhere but under the part:
   `BED_MESH_PROFILE REMOVE=90.0c_50.0c`, then `CXSAVE_CONFIG`. The next job probes it again. The name does not say which plate was on.

While it is on, `patches/apply.sh --check` reports `gcode_macro` as MISSING, and a plain `apply.sh` refuses that one file and leaves it alone.
If it stays, the cfg goes in `patches/remote.sh` and the `START_PRINT` lines in `patches/gcode_macro.patch`. Until then a firmware update that
deletes the cfg but keeps `printer.cfg`, as on 18 Nov, stops Klipper on the missing include; deleting the `[include mesh_if_needed.cfg]` line clears it.

### Rung 5: guarded restart

[`ladder/rung5-guarded-restart.patch`](ladder/rung5-guarded-restart.patch), **not on the printer**. It adds a script that restarts Klipper, waits for
the motor controllers, sends one `FIRMWARE_RESTART`, and waits for them again. No cfg file changes, so the soak and the area mesh are untouched.
After a first start like 29 Nov's it prints, here from a run against a faked printer, quicker than the real one:

```
2026-12-29 23:03:39 by hand: first start: shutdown: {"code":"key798", "msg":"Motor connection failed, exceeding maximum retry count", "values":["e"]} Once resolved
2026-12-29 23:03:45 by hand: after firmware restart: motors ready
```

**Upstream guards only `SAVE_CONFIG`, and none of our four faults is logged as following one**: they came after plain Klipper restarts. So the script
also runs by hand, in place of `/etc/init.d/klipper restart`. `SAVE_CONFIG` starts the same script by itself.

| Restart | Guarded |
|---|---|
| `python3 /usr/share/klipper/klippy/k2_guarded_restart.py` | yes |
| `SAVE_CONFIG`, from Fluidd or a macro (`BEDPID`, `NOZZLE_PID`) | yes |
| `CXSAVE_CONFIG`, which print starts run | nothing restarts, as today |
| `/etc/init.d/klipper restart`, `RESTART`, `FIRMWARE_RESTART`, a power-on, the restart `shop watch` does itself | no |

**It is slower**: about 80 s in place of about 53 (added up from 53 s for a Klipper restart, 1 Dec, and 24 s for `FIRMWARE_RESTART`, 30 Nov).

Apply, from this folder, with no job running (the restart turns the heaters off):

```
ssh root@192.168.0.190 'cd / && patch -p1 --dry-run' < ladder/rung5-guarded-restart.patch   # two files, no FAILED; else stop
ssh root@192.168.0.190 'cd / && patch -p1' < ladder/rung5-guarded-restart.patch
ssh root@192.168.0.190 python3 /usr/share/klipper/klippy/k2_guarded_restart.py   # ends with "motors ready"
```

Undo:

```
ssh root@192.168.0.190 'cd / && patch -p1 -R && rm usr/share/klipper/klippy/k2_guarded_restart.py' < ladder/rung5-guarded-restart.patch
ssh root@192.168.0.190 /etc/init.d/klipper restart
```

Use:

1. Restart with the last apply line. It refuses while a job is printing or paused; the plain restart is still there for a job that is stuck.
2. If it ends in `NOT READY`, do not home. It never tries a second time.
3. Count, against the four in November: `ssh root@192.168.0.190 grep first /mnt/UDISK/printer_data/logs/guarded_restart.log`.
   Each line is one restart: `motors ready`, or the fault. Log the count below.

If it stays, both files go in `patches/`. A firmware update that resets `configfile.py` only brings back the plain restart after `SAVE_CONFIG`.

### Rung 6: start guards

[`ladder/rung6-start-guards.patch`](ladder/rung6-start-guards.patch), **not on the printer**. Two upstream modules: a fast stop, so Cancel
ends the soak and the mesh early, and a safe-XY guard, which lowers the bed to Z 30 before the move to bed centre that comes ahead of
Z homing, when the firmware's own pre-print approach has left the nozzle at the bed. No file of ours or the firmware's changes but one include line in `printer.cfg`.

An ASA start, chamber stuck at 45 °C as on 16 Nov, Cancel pressed at 10 minutes (simulated: our saved macros, the hardware faked):

| | `START_PRINT` lets go at |
|---|---|
| Today | 47 min: whole soak, mesh, purge |
| Upstream's fast stop as shipped | 45 min: it does not know our soak |
| Rung 6, with our two soak macros added to its list | 10 min |

What each would have done in November:

| | Fast stop | Safe-XY guard |
|---|---|---|
| 16 Nov, soak ended only by an emergency stop | Unknown. That soak was sent by a script with no job running, and whether Cancel reaches the module then is not known. In a job, yes | Nothing |
| 22 Nov, bed gouge | Nothing | **Nothing.** It acts just before Z homing; the nozzle dragged earlier, in Y and X homing, after a jog by hand to Z -1.67 |

What covers the gouge is our own lift to Z 5 in `sensorless.cfg`, live since 22 Nov. The guard is for a different start: the firmware
relabels Z as the maximum, approaches to Z 20 and stops early against the nozzle.

**What Cancel still does not do:**

- It does not cut short a wait for the bed or nozzle to heat: a cancel 5 minutes into a cold 31-minute bed heat-up lets go at 31.
- It does not turn the heaters off after an ASA or ABS job. Our heat hold starts, as after any such job today: `HEAT_HOLD_OFF` ends it.

Apply, from this folder, with no job running (the restart turns the heaters off):

```
ssh root@192.168.0.190 'tar -czf - -C /mnt/UDISK/printer_data config' > ~/k2-backups/$(date +%F-%H%M)-config.tar.gz
ssh root@192.168.0.190 'cd /usr/share/klipper/klippy && grep -l cancel_pending gcode.py && grep -rl SAFE_MOVE_Z extras'   # gcode.py and a prtouch_v3 file; else stop
ssh root@192.168.0.190 'cd / && patch -p1 --dry-run' < ladder/rung6-start-guards.patch   # four files, no FAILED; else stop
ssh root@192.168.0.190 'cd / && patch -p1' < ladder/rung6-start-guards.patch
ssh root@192.168.0.190 /etc/init.d/klipper restart   # wait a minute, then check it is ready
curl -s 'http://192.168.0.190:7125/printer/objects/query?k2_start_print_fast_stop'   # "active": true, "stock_mesh_cancel": true
```

Undo, the same way:

```
ssh root@192.168.0.190 'cd / && patch -p1 -R && rm mnt/UDISK/printer_data/config/start_guards.cfg usr/share/klipper/klippy/extras/k2_prtouch_safe_xy.py usr/share/klipper/klippy/extras/k2_start_print_fast_stop.py' < ladder/rung6-start-guards.patch
ssh root@192.168.0.190 /etc/init.d/klipper restart
```

Use:

1. Fast stop, one dry run with no filament: start a small ASA job, wait for `Chamber soak: waiting` on the console, press Cancel.
   `Heat soak stopped by print cancellation` should follow within a second or two. Then `HEAT_HOLD_OFF`. Log it below.
2. The guard needs nothing. When it acts, `klippy.log` has a `[PRTOUCH_SAFE_XY]` line; none in a month of starts says this printer rarely needs it.

If it stays, the cfg and both modules go in `patches/remote.sh`. Until then a firmware update that deletes any of the three but keeps `printer.cfg`,
as on 18 Nov, stops Klipper; deleting the `[include start_guards.cfg]` line clears it.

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

**After a firmware update,** check: `patches/apply.sh --check` (every change of ours, SSH and adbd included).
The update of 18 Nov reset the stock config files.

## Klipper patches

Every change of ours on the printer, kept in `patches/` as diffs against the factory files in `/rom`, plus our own cfg files.
`patches/apply.sh --check` lists each as ok or MISSING; `patches/apply.sh` re-applies what is missing, then restart Klipper.
The list: `patches/remote.sh`. A new change to the printer is not done until it is in that list.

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
- 2026-11-30 20:50: step 4 survey, nothing changed. Stock Klipper here has no `ADAPTIVE=1`, but `BED_MESH_CALIBRATE` takes `MESH_MIN`, `MESH_MAX` and `PROBE_COUNT`, and `[exclude_object]` is on. Creality's probe module (`prtouch_v3_wrapper.so`) replaces `BED_MESH_CALIBRATE` and has its own area leveling: given `GCODE_FILE=` it reads the file ("Region Levelling"), switch `regional_prtouch_switch` (commented out in `printer.cfg`, default on), `regional_prtouch_percentage` 0.8. Only `BED_MESH_CALIBRATE_START_PRINT` passes `GCODE_FILE`, and only the screen calls it; our START_PRINT does not mesh. Saved mesh today: full bed, 9 x 9, 5–345 mm. OrcaSlicer files already carry `EXCLUDE_OBJECT_DEFINE` polygons. Purge already goes to the rear chute (`NOZZLE_CLEAR`, `BOX_NOZZLE_CLEAN`). Untested: whether area leveling actually shrinks the mesh.
- 2026-11-30 20:35: area leveling tested during an ASA heat soak (bed 90, chamber 50, both held): `G28`, then `BED_MESH_CALIBRATE GCODE_FILE='k2-nozzle-wiper_ASA_38m.gcode'` (snapshot `~/k2-backups/2026-11-30-2100-config.tar.gz`, 35 files; old mesh kept in memory as profile `full_20261130`, not saved). It read the part's extent (157–193 x 149–198 mm), re-probed the 3 x 3 block of the 9 x 9 grid around it (132.5–217.5 mm) plus check points along the front and left edges, and merged them into the full-bed mesh: 52 touches, 124 s. So stock firmware already meshes where the part sits; the result is still a full-bed mesh, refreshed only near the part.
- 2026-11-30 20:55: step 4 written on the owner's yes: in START_PRINT after `CHAMBER_SOAK`, when the screen has not already levelled, `M190` then `BED_MESH_CALIBRATE GCODE_FILE='{printer.print_stats.filename}'` (original `gcode_macro.cfg.bak-20261130` beside it). Not live yet: loading it needs a Klipper restart, which turns the heaters off, so it waits until the ASA soak and print are done. Undo: copy the backup over `gcode_macro.cfg`, restart.
- 2026-11-30 21:05: live, on the owner's order before the ASA print: `FIRMWARE_RESTART`, ready in ~24 s, no `key798`; bed 90 and chamber 50 (`M141`) set again at once (bed dipped to 86 °C, chamber held 49.5). Live START_PRINT carries `GCODE_FILE=`. Mesh is back to the saved full-bed one until the first print re-probes.
- 2026-12-01: second look at the Rcpilot33 suite, by three research sub-agents (their reads, not re-read, except where marked). Nothing changed on the printer.
  - Firmware is 1.1.8.0, not 1.1.7.0: `upgrade-server.log` shows `sys = 1.1.5.5`, `1.1.6.1`, `1.1.7.0`, then `1.1.8.0` (re-read 2026-12-01); the 18 Nov update was that one. Upstream's VALIDATION.md (deleted upstream 26 Nov, read from git history) records 1.1.8.0 validated on 18 Nov for the stock probe and Cartographer; its README range for the Plus is 1.1.3.13 to 1.1.8.0, and its after-update repair accepts only that range.
  - `~/k2-improvements` sits at `2a7a86e` (29 Oct), 61 commits behind upstream `1e55f90` (26 Nov); the 30 Nov inventory read the old one. The GitHub fork's listed parent is Jamin Collins's archived repo; its `main` is Rcpilot33's history.
  - A macro defined twice (read: `configfile.py` on the printer): sections of the same name merge and the last `gcode:` parsed replaces the earlier one whole. Upstream's installer puts its `custom/main.cfg` include last in `printer.cfg`, and `custom/overrides.cfg` last inside that, so upstream wins over stock and `overrides.cfg` wins over upstream. `rename_existing` cannot wrap a macro of the same name.
  - Only `START_PRINT` and `M191` collide with ours. `CHAMBER_*`, `HEAT_HOLD`, `BED_VIEW`, `END_PRINT` and `_IF_HOME_Z` do not. Installed as is, upstream's `START_PRINT` replaces ours, so our capped soak and `GCODE_FILE` area mesh are dropped without a message; it also sets `forced_leveling: false`, which stops the screen's mesh, so "both mesh paths would run" (30 Nov session) was wrong.
  - Upstream's soak (`M191` "bed assist") raises the bed to 105 C at Z195 with fans cycling and has no time cap; 105 C is past this bed's fault line (16 Nov). It keeps Creality's bed-first rule, which our `heaters.py` patch removes. Upstream settings: `bed_assist_bed_target`, `bed_assist_enabled` in `overrides.cfg`. Upstream touches none of our three patched Python files.
  - Upstream's mesh: `MESH_IF_NEEDED` loads a saved profile named for bed and chamber temperature, or probes once and saves it; `Z_TILT_ADJUST` every print.
  - Every menu feature needs the bootstrap first: Entware under `/mnt/UDISK/opt`, root's home moved to `/mnt/UDISK/root`. The menu installs one feature at a time and has no uninstall. Cfg and Python drops copied by hand work without the bootstrap (inferred).
  - Cartographer (V4 AIO named as supported, USB only, no CAN path) needs the whole core stack, replaces six Klipper Python files with no backup, removes `[prtouch_v3]` from `printer.cfg`, and uses a USB bridge binary with no published source. Its back-out is a known-good stock backup or a factory reset. Mesh 50 x 50 (6.7 mm spacing against 42.5 mm today). The published mount (MakerWorld 1174588) is drawn for the V3 right-angle probe; whether the V4 AIO fits it is unread.
  - Field reports (21 GitHub issue threads, 5 Creality forum threads; Reddit not reachable): no unbootable printer found; the breakages reported are on firmware 1.1.2 to 1.1.3 with the archived original repo. The maintainer works nearly alone (385 of 505 commits). No third-party report on 1.1.7.0 or 1.1.8.0. Sources disagree on whether a factory reset deletes `printer_data`.
- 2026-12-01: rung 1. `apply.sh` now covers all 12 changes: three Python patches, `gcode_macro.cfg` and `sensorless.cfg` as diffs against `/rom/usr/share/klipper/config/F008_CR0CN240319C13`, our two cfg files, the `printer.cfg` includes and bed `check_gain_time`, dropbear key-only, adbd off. Tested on a factory copy in the printer's `/tmp`: check 12 MISSING, apply, check 12 ok, second apply changes nothing, result matches live. Live `--check`: 12 ok. Busybox `patch` places a hunk wherever its context matches, so the 3-line-context macro diff landed in the wrong macro; the macro diff carries 25 lines.
- 2026-12-27: rung 3 written as `ladder/rung3-screw-turns.patch`, not applied; the printer was off the network. Module and screw positions are upstream's at `3c99a7d` (26 Nov), the newest that touches them; the macro is ours. Checked on copies: busybox `patch` applies it to both 30 Nov snapshots and to one with `wipe_tube_brush.cfg` included, and the undo gives every file back byte for byte. Klipper 0.12's config reader finds two new sections and no change in the 167 others, soak and area mesh included. The macro and module ran against the stock `probe.py` of firmware 1.1.5.5 (upstream's copy) with a stand-in toolhead: idle, unhomed, printing, paused. Not checked: 1.1.8.0's `probe.py`, the screw positions and thread (M4, 0.7 mm) on this bed, and which way a turn moves it.
- 2026-12-29: rung 4 written as `ladder/rung4-bed-meshes.patch`, not applied. The idea and the profile names are upstream's (`features/macros/bed_mesh`, at `3c99a7d`); the macro is ours. Checked on copies: busybox `patch` applies and undoes it byte for byte on both 30 Nov snapshots and on today's config rebuilt from them, with or without rung 3, in either order. Creality's published Klipper source (`K2_Series_Klipper`, `bc0a520`) reads the result with one section added and only `START_PRINT` changed. Eight starts run on that source's own macro, profile and config code, with motion, heaters and probe faked, did what the table in Rung 4 says, and a saved mesh came back after a restart. Two facts from the same source: with `forced_leveling: true` the firmware levels before a file's first line on the first job after a restart or after the motors go off, and then our `START_PRINT` re-probe is skipped; and the compiled probe module, run under ARM emulation as far as its first touch, starts an area re-probe from the mesh in use, not from the saved `default`. Not checked: firmware 1.1.8.0's own copies of those files, and anything on the printer.
- 2026-12-29: rung 5 written as `ladder/rung5-guarded-restart.patch`, not applied; the printer was off the network. The order of steps is upstream's (`features/save-config-restart`, at `fdead02`); the script is ours, in Python because upstream's needs `curl`, which it installs itself. Left out of upstream's `configfile.py`: deleting all but five `printer-*.cfg` backups, skipping an unchanged `CXSAVE_CONFIG`, and the emergency stop when recovery fails (the firmware already refuses `G28` until the motors are ready). Its 60 s wait is 120 here, since a restart has taken 53. Checked on copies: busybox `patch` applies and undoes it on both 30 Nov snapshots beside Creality's published Klipper source (`bc0a520`), with and without rungs 3 and 4; stock and patched `configfile.py` read all 167 sections alike and save the same file; 17 restarts against a faked Moonraker, `key798` on the first start and on both among them, ended as they should. `CXSAVE_CONFIG`, which print starts run, is a method of its own there with its restart commented out: run alone it starts nothing and says nothing, before and after the patch. `motor_ready` is a name in that source's compiled `motor_control_wrapper` and the field upstream's script waits on; if the printer does not report it, the script says so after the first start and stops. Not checked: that field read from a real printer, firmware 1.1.8.0's own `configfile.py`, whether Moonraker on the printer answers a local caller without a key (upstream relies on it), whether `key798` can still come after the motors read ready, and a real restart. Seen on the way: that published source already has an `extras/screws_tilt_adjust.py`, a different one from rung 3's; if the printer has it too, rung 3's dry run stops on it.
- 2026-12-30: rung 6 written as `ladder/rung6-start-guards.patch`, not applied; the printer was off the network. Both modules are upstream's (`features/macros/start_print`: the guard at `9699ed5`, the fast stop at `3cb2fda`, both current at `fdead02`); the one change is `CHAMBER_SOAK` and `_CHAMBER_SOAK_STEP` added to the fast stop's list. Checked on copies: busybox `patch` applies and undoes it on both 30 Nov snapshots and on today's config rebuilt from them, with rungs 3, 4 and 5 before or after it, 32 of 32 back byte for byte. Creality's published Klipper source (`bc0a520`) reads all 167 sections unchanged and two added. Starts run on that source's own macro and command code, hardware faked: with no cancel, ASA and PLA send the same commands at the same second as before, soak and area mesh included, except that the soak's 15 s waits are counted by the module instead of `G4`; the cancel cases are in Rung 6. The published source is older than Creality's cancel feature (firmware 1.1.5.5), so that part of the command loop was a stand-in, modelled as in upstream's tests; upstream reports the real one tested on a 1.1.5.5 printer. Not checked: firmware 1.1.8.0's own `gcode.py` and `SAFE_MOVE_Z` (the Apply grep looks for both; without `SAFE_MOVE_Z` Klipper would not start), whether 1.1.8.0's Cancel also breaks a bed-heating wait, and both dry runs. Seen on the way, already so before this rung: a `#` in a job's file name makes our area-mesh line fail, `Malformed command args`.
