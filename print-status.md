# Print status

One row per project: where it stands, from the user's word. Updated 2026-12-04.
Evidence for "printed" is the K2 Plus job history; a project is never done on a guess.
Kept by the `print-status` skill; `uv run python .claude/skills/print-status/report.py` prints the report and its lint.

Last print is the date of the last job we attempted, finished or not; blank where no one has recorded it.
Problems are what went wrong on that job, once someone has seen it; blank is "none seen", not "none".

| Project | State | Last print | Problems with the last print | Next, notes |
|---|---|---|---|---|
| [halmet-enclosure-mount](projects/halmet-enclosure-mount/) · [out](projects/halmet-enclosure-mount/out/) | done | | | |
| [din-rail-psu-mount](projects/din-rail-psu-mount/) · [out](projects/din-rail-psu-mount/out/) | done | | | |
| [heater-fan-mount](projects/heater-fan-mount/) · [out](projects/heater-fan-mount/out/) | next, ASA-CF | 2026-11-22 | the reprint fell at layer 420 (k2-plus-mods printer notes, Camera) | collar and spigot gauges fit (user, 2026-11-28), no retest; the print proves the fan, PWM board, knob, LED window and the three parts together |
| [desk-presence-sensor](projects/desk-presence-sensor/) · [out](projects/desk-presence-sensor/out/) | done, in use | | | the user is happy with the last print; a new back plate maybe, TBD |
| [bme688-cabin-screen](projects/gas-sensors/bme688-cabin-screen/) · [out](projects/gas-sensors/bme688-cabin-screen/out/) | done | | | |
| [printer-chute-transition](projects/printer-chute-transition/) · [out](projects/printer-chute-transition/out/) | done, functional | | friction fit poor | attach with tape or similar, no cyanoacrylate |
| [calibration](projects/calibration/) · [out](projects/calibration/out/) | printed, not reviewed | | | review card: what the prints show |
| [photocell-flame-pod](projects/photocell-flame-pod/) · [out](projects/photocell-flame-pod/out/) | next, priority 1 | | | fit is good; reprint for the finish with the flame glyph on the cover, 3 shells + 3 covers on one plate (modelled); no gauge |
| [onefinity-probe-holder](projects/onefinity-probe-holder/) · [out](projects/onefinity-probe-holder/out/) | next | | | never printed; no gauge |
| [esp32-mrd066a-mount](projects/esp32-mrd066a-mount/) · [out](projects/esp32-mrd066a-mount/out/) | needed, not high priority | | | never printed |
| [esp32-freenove-mount](projects/esp32-freenove-mount/) · [out](projects/esp32-freenove-mount/out/) | needed, not high priority | | | never printed |
| [din-rail-clips-plate](projects/din-rail-clips-plate/) · [out](projects/din-rail-clips-plate/out/) | started, outcome unknown | 2026-11-26 | | started 2026-11-26; asked 2026-12-04, the user: "I don't remember" |
| [k2-nozzle-wiper](projects/k2-nozzle-wiper/) · [out](projects/k2-nozzle-wiper/out/) | spring plate printed, not yet looked at | 2026-12-04 | two start-probe faults (`key22`) on the same file overnight before it ran; the last frame shows the tall centre part rough and tangled at its top, strings off the left part | `k2-nozzle-wiper_gauge-springs.gcode` (ASA, epoxy plate, cartridges A and B on one rail) completed 08:51, 34 min. Next: the owner's read of both springs; the 2026-12-01 comb and screw scale still to read; mount still pencil |
| [k2-plus-y](projects/k2-plus-y/) · [out](projects/k2-plus-y/out/) | next, ASA, reprint | 2026-12-01 | fell over between layers 42 and 50 on the `k2-wiper-y-asa` plate | now an 8 mm foot and a 5 mm outer brim, `out/k2-plus-y_scad.gcode` alone, 1 h 38, 30.9 g, epoxy plate |
| [k2-drag-chain-link](projects/k2-drag-chain-link/) · [out](projects/k2-drag-chain-link/out/) | printed, fit untested | 2026-11-29 | | one link and clip, ASA-CF, epoxy plate, 15 min; next is the fit on the K2 Plus chain |
| [halmet-piezo-pod](projects/halmet-piezo-pod/) · [out](projects/halmet-piezo-pod/out/) | new design, from scratch | | the box blocks too much sound and its vent holes are not exposed | not a reprint |
| [din-rail-bench-stand](projects/din-rail-bench-stand/) · [out](projects/din-rail-bench-stand/out/) | needs more work | | | never printed |
| [esp32-freenove-universal-mount](projects/esp32-freenove-universal-mount/) · [out](projects/esp32-freenove-universal-mount/out/) | done | | | Freenove universal breakout board; other boards get their own project |
| [shower-sump-platform](projects/shower-sump-platform/) · [out](projects/shower-sump-platform/out/) | next, after the small parts | | | not printed |
| [lux-capsule](projects/lux-capsule/) · [out](projects/lux-capsule/out/) | needs design work | | | |
| [segment-display-enclosure](projects/segment-display-enclosure/) · [out](projects/segment-display-enclosure/out/) | low priority | | | another one not needed now |
| [rudder-angle-sensor](projects/rudder-angle-sensor/) · [out](projects/rudder-angle-sensor/out/) | low priority | | | |
| [rudder-sensor-pedestal](projects/rudder-sensor-pedestal/) · [out](projects/rudder-sensor-pedestal/out/) | low priority | | | |
| [bme688-halpi2](projects/gas-sensors/bme688-halpi2/) · [out](projects/gas-sensors/bme688-halpi2/out/) | designed, not printed | | | gauge first: `out/bme688-halpi2_gauge.3mf` (README) |
| [k2-bowden-strain-relief](projects/k2-bowden-strain-relief/) · [out](projects/k2-bowden-strain-relief/out/) | built for ASA-CF fit test, not printed | | | the print is the fit test; nothing measured on this printer (README) |
| [k2-chain-cover](projects/k2-chain-cover/) · [out](projects/k2-chain-cover/out/) | built for ASA-CF fit test, not printed | | | the print is the fit test; nothing measured on this printer (README) |
| [k2-clip-in-filament-buffer-side-mount](projects/k2-clip-in-filament-buffer-side-mount/) · [out](projects/k2-clip-in-filament-buffer-side-mount/out/) | redrawn, reprint pending | 2026-12-04 | clips snapped off flush with the plate at a layer line when the welded fin combs were picked out (owner's photos, per README) | redrawn part: plate 2.5, root fillets, turned 45°, two breakaway fins; not yet reprinted |
| [k2-nozzle-cam-mount](projects/k2-nozzle-cam-mount/) · [out](projects/k2-nozzle-cam-mount/out/) | designed, not printed | | | gauge settles the bore before the mount prints; print pose not chosen (README) |
| [k2-rear-exhaust](projects/k2-rear-exhaust/) · [out](projects/k2-rear-exhaust/out/) | drawn to scale, not ready to print | | | gauge the foot alone, with the door, before a full print (README) |
| [nozzle-cam-sleeve](projects/nozzle-cam-sleeve/) · [out](projects/nozzle-cam-sleeve/out/) | designed, not printed | | | print the bore gauge first: rings at 0.2, 0.4, 0.6 mm over the 5.4 head (README) |
| [one-wire-bus-board](projects/one-wire-bus-board/) · [out](projects/one-wire-bus-board/out/) | designed, not printed | | | four forms drawn, a comparison to order from (commit baa2154) |
| [one-wire-enclosure](projects/one-wire-enclosure/) · [out](projects/one-wire-enclosure/out/) | designed, not printed | | | hole positions photo-based until the caliper list at the foot of the README is done (README) |
| [symphony-head-mirror](projects/symphony-head-mirror/) · [out](projects/symphony-head-mirror/out/) | outline drawn, not printed | | | DXF outline from tape and speed-square readings (commit 2d9a94b) |
| [tool-caddy](projects/tool-caddy/) · [out](projects/tool-caddy/out/) | prototype, not printed | | | numbers owner-stated, not calipered; gauge first for the post and shaft fit (README) |
| [workshop-relay-box](projects/workshop-relay-box/) · [out](projects/workshop-relay-box/out/) | first draft, not printed | | | not ready to print; gauge before a full print: relay-board floor corner, one pier, a lid corner (README) |

## Indefinitely deferred

Never mention these in a status, queue or "not printed yet" answer. Only a direct question about one brings it up.

- imu-tray
- halpi2-endpoint-box
- lux-sensor-mount
- lux-tube-cap
- outside-sensor-pod
- gv30-lux-mount
- small-box-sensors
