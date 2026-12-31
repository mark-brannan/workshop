# Print status

One row per project: where it stands, from the user's word. Updated 2026-12-20.
Evidence for "printed" is the K2 Plus job history; a project is never done on a guess.
Kept by the `print-status` skill; `uv run python .claude/skills/print-status/report.py` prints the report and its lint.

Last print is the date of the last job we attempted, finished or not; blank where no one has recorded it.
Problems are what went wrong on that job, once someone has seen it; blank is "none seen", not "none".

| Project | State | Last print | Problems with the last print | Next, notes |
|---|---|---|---|---|
| [gridfinity-wire-spool-holder](projects/gridfinity-wire-spool-holder/) · [out](plates/out/) | done | [2026-12-10](projects/gridfinity-wire-spool-holder/prints/2026-12-10_gridfinity-wire-spool-holder.jpg) | | the user (2026-12-11): "the wire spool caddy was a success!"; downloaded model, 7 M3x8 screws |
| [halmet-enclosure-mount](projects/halmet-enclosure-mount/) · [out](projects/halmet-enclosure-mount/out/) | done | | | |
| [din-rail-psu-mount](projects/din-rail-psu-mount/) · [out](projects/din-rail-psu-mount/out/) | done | | | |
| [heater-fan-mount](projects/heater-fan-mount/) · [out](projects/heater-fan-mount/out/) | next, ASA-CF | 2026-11-22 | the reprint fell at layer 420 (k2-plus-mods printer notes, Camera) | collar and spigot gauges fit (user, 2026-11-28), no retest; the print proves the fan, PWM board, knob, LED window and the three parts together; reprint TBD, the user (2026-12-05): "I'm going to try sanding the version we have to avoid wasting filament on a reprint" |
| [desk-presence-sensor](projects/desk-presence-sensor/) · [out](projects/desk-presence-sensor/out/) | done, in use | | | the user is happy with the last print; a new back plate maybe, TBD |
| [bme688-cabin-screen](projects/gas-sensors/bme688-cabin-screen/) · [out](projects/gas-sensors/bme688-cabin-screen/out/) | done | | | |
| [printer-chute-transition](projects/printer-chute-transition/) · [out](projects/printer-chute-transition/out/) | done, functional | | friction fit poor | attach with tape or similar, no cyanoacrylate. Obsolete once the rear exhaust design is finished (user, 2026-12-05) |
| [calibration](projects/calibration/) · [out](projects/calibration/out/) | printed, not reviewed | [2026-11-25](projects/calibration/prints/2026-11-25_max_flow_PETG.jpg) | | ledger: melt-rate test (max_flow PETG) 2026-11-25; tolerance print 2026-11-21, no frame kept; review card: what the prints show |
| [photocell-flame-pod](projects/photocell-flame-pod/) · [out](projects/photocell-flame-pod/out/) | next, not urgent |  |  | the user (2026-12-05): "not urgent"; fit is good; reprint for the finish with the flame glyph on the cover, 3 shells + 3 covers on one plate (modelled); no gauge |
| [onefinity-probe-holder](projects/onefinity-probe-holder/) · [out](projects/onefinity-probe-holder/out/) | printed, fit tried by the owner; redraw in progress | [2026-12-10](projects/onefinity-probe-holder/prints/2026-12-10_probe-holder-exhaust-test-asa.jpg) | the owner (2026-12-10): the square "is a little bit undersized...it works", "a little play, a few mm at least"; flat side down, "a little extra play", "it feels like maybe the cradle is not a perfect 90 degrees" | taken off the plate and tried with the probe both ways (owner, 2026-12-10): "generally I am happy with the onefinity probe mount. I think I would tweak a few things (maybe not to reprint, but to publicly share it). I would decrease the overall depth of the part so it doesn't stick out from the wall as much."; redraw in progress, no reprint asked for; words and photos in the [print log](projects/onefinity-probe-holder/prints/log.md); first print, 2026-12-10, ASA, on the `probe-holder-exhaust-test-asa` plate with the rear-exhaust test print; not watched; gauge skipped (owner, 2026-12-10), so this print was the first test of its fits; the user (2026-12-05): "Yes, but not highest priority" |
| [esp32-mrd066a-mount](projects/esp32-mrd066a-mount/) · [out](projects/esp32-mrd066a-mount/out/) | needed, not high priority | | | never printed |
| [esp32-freenove-mount](projects/esp32-freenove-mount/) · [out](projects/esp32-freenove-mount/out/) | needed, not high priority | | | never printed |
| [din-rail-clips-plate](projects/din-rail-clips-plate/) · [out](projects/din-rail-clips-plate/out/) | started, outcome unknown | 2026-11-26 | | started 2026-11-26; asked 2026-12-04, the user: "I don't remember" |
| [k2-nozzle-wiper](projects/k2-nozzle-wiper/) · [out](projects/k2-nozzle-wiper/out/) | mostly done: installed, in use | [2026-12-13](projects/k2-nozzle-wiper/prints/2026-12-13_k2-wiper-bare.jpg) | the owner (2026-12-15): the brush holder's cleats "didn't hold and it droops down worse than before"; "the screws stick out too much"; "not enough overlapping surface on the upper cleats" | Next print: plate `k2-wiper-bare`, sliced 2026-12-23, ASA 9.11 g, 47m58s: mount, brush holder and the redrawn tube holder together (owner, 2026-12-23: "update the plate to use the newer (modified) tube holder"), its dovetail socket up, its ears cut flat for it ("Printing the dovetail overhanging did not come out too nice"). Also sliced: `k2-wiper-mount-holder` (mount and brush holder), `k2-wiper-tube-holder` (the tube holder alone, 1.33 g, 16m17s). The tube holder is back on its dovetail (owner, 2026-12-22: "The forward cleat (on the ptfe tube holder) was bad"); the brush holder has 2.8 over its top cleat, no gap in either cleat's slot (sand the slopes to seat it), a small recess over each screw head, and is 25 long, was 30, its bristle walls cut back to under half. Printed 2026-12-13 on `k2-wiper-bare` (ASA, 33 min, finished): mount and holder on two cleats, top and bottom, the hook's head on a one-line fin inside the holder; the mount carries the S's cleat and shelf (the S itself not on the plate), ASA 8.26 g, 46m07s. French-cleat brush holder and mount printed 2026-12-09, not yet looked at by the user. Before that: bare mount with the brush rail 3.0 lower, its brush holder and the S, installed (ASA, 2026-12-08, 4.39 g). The user (2026-12-08): "It's good enough to print with now", and "the brush is still sagging a little low". Cradle changes under consideration (user): a dovetail like the spring's, set higher on the screw plate to stop the sag, and the cradle walls brought up alongside the bristles to hold them in and brace on the mount |
| [k2-plus-y](projects/k2-plus-y/) · [out](projects/k2-plus-y/out/) | printed, fit check | 2026-12-04 |  | `k2-plus-y_scad.gcode` completed 2026-12-04 23:31, 1 h 25, 30.9 g (ledger); the user (2026-12-05): "it needs a fit check and maybe some refinement or mirroring" |
| [k2-drag-chain-link](projects/k2-drag-chain-link/) · [out](projects/k2-drag-chain-link/out/) | printed, fit later | 2026-11-29 |  | one link and clip, ASA-CF; the user (2026-12-05): "No reprint needed...the fit is going to be challenge and takes down time. need to come back to it and not top 5 right now" |
| [halmet-piezo-pod](projects/halmet-piezo-pod/) · [out](projects/halmet-piezo-pod/out/) | new design, from scratch | | the box blocks too much sound and its vent holes are not exposed | not a reprint |
| [din-rail-bench-stand](projects/din-rail-bench-stand/) · [out](projects/din-rail-bench-stand/out/) | needs more work | | | never printed |
| [esp32-freenove-universal-mount](projects/esp32-freenove-universal-mount/) · [out](projects/esp32-freenove-universal-mount/out/) | done | | | Freenove universal breakout board; other boards get their own project |
| [shower-sump-platform](projects/shower-sump-platform/) · [out](projects/shower-sump-platform/out/) | printed, not looked at by the user | [2026-11-26](projects/shower-sump-platform/prints/2026-11-26_shower-sump-platform_scad_PETG_2h6m.jpg) | | ledger: completed, PETG, 55.53 g; was "next, after the small parts" |
| [lux-capsule](projects/lux-capsule/) · [out](projects/lux-capsule/out/) | needs design work | | | |
| [bme688-halpi2](projects/gas-sensors/bme688-halpi2/) · [out](projects/gas-sensors/bme688-halpi2/out/) | designed, not printed | | | |
| [k2-bowden-strain-relief](projects/k2-bowden-strain-relief/) · [out](projects/k2-bowden-strain-relief/out/) | printed, fit untested | [2026-12-05](projects/k2-bowden-strain-relief/prints/2026-12-05_k2-wiper-bowden-relief.jpg) | frame shows curly strings on the add-on's top at layer 41 (agent's reading) | printed in ASA on the `k2-wiper-bowden-relief` plate with the nozzle wiper, 2026-12-05. Next: the user's read of the part, then the fit test on the extruder; nothing measured on this printer (README) |
| [k2-chain-cover](projects/k2-chain-cover/) · [out](projects/k2-chain-cover/out/) | built for ASA-CF fit test, not printed | | | the print is the fit test; nothing measured on this printer (README) |
| [k2-clip-in-filament-buffer-side-mount](projects/k2-clip-in-filament-buffer-side-mount/) · [out](plates/out/) | printed 2026-12-11, ASA, not yet looked at by the user | [2026-12-11](projects/k2-clip-in-filament-buffer-side-mount/prints/2026-12-11_buffer-mount-under-asa.jpg) |  | holes-behind variant alone, in its 45° pose (owner, 2026-12-11: "It should (intentionally) be printed on a 45 degree for strength"): `plates/out/buffer-mount-under-asa.gcode`, 31.65 g, 1 h 42 (Orca), ASA, outer brim, 100 % infill; hook fins under the upper hook tips, which began in mid-air (2026-12-11); approved to print when the printer is free; the user (2026-12-05): "this is important...but needs a drawing with the Y and the printer to see if we can fit it all in nicely" |
| [k2-nozzle-cam-mount](projects/k2-nozzle-cam-mount/) · [out](projects/k2-nozzle-cam-mount/out/) | designed, not printed | | | print pose not chosen (README) |
| [k2-rear-exhaust](projects/k2-rear-exhaust/) · [out](projects/k2-rear-exhaust/out/) | shell printed 2026-12-17 (spool ran out on the last layer, resumed); adapter-bracket-lid-door plate printed 2026-12-18, not yet looked at by the owner; cone-hinge test fit: "a decent fit" (owner, 2026-12-16) | 2026-12-18 | | The shell, 2026-12-17: the owner saw poor bonding on the layer after the first resume ("we just didn't have good adhesion between the prior later and new layer"); not yet looked at off the plate. Before the shell: test print (left bracket with 45° corner gussets, cut-away shell piece with its breakaway fin) and the two gravity vent lids printed 2026-12-10, ASA, on the `probe-holder-exhaust-test-asa` plate; not watched; still on the plate, then a lid tried on the bracket by the user, 2026-12-10: a gentle breath from below flips it up and back and it drops between the saddle and the wall, "'locked' upright"; the hinge redrawn as a cone hinge, pencil, unprinted. Before that: test piece (bracket and shell) printed 2026-12-08, not yet looked at by the user; the user (2026-12-07): should be "near the top" of the list |
| [nozzle-cam-sleeve](projects/nozzle-cam-sleeve/) · [out](projects/nozzle-cam-sleeve/out/) | designed, not printed | | | |
| [one-wire-bus-board](projects/one-wire-bus-board/) · [out](projects/one-wire-bus-board/out/) | designed, not printed | | | four forms drawn, a comparison to order from (commit baa2154) |
| [one-wire-bus-case](projects/one-wire-bus-case/) · [out](projects/one-wire-bus-case/out/) | designed, not printed | | | tray and lid for the pinwheel board; the case prints next, no gauge (owner, 2026-12-22) |
| [one-wire-enclosure](projects/one-wire-enclosure/) · [out](projects/one-wire-enclosure/out/) | designed, not printed | | | hole positions photo-based until the caliper list at the foot of the README is done (README) |
| [symphony-head-mirror](projects/symphony-head-mirror/) · [out](projects/symphony-head-mirror/out/) | outline drawn, not printed | | | DXF outline from tape and speed-square readings (commit 2d9a94b) |
| [tool-caddy](projects/tool-caddy/) · [out](projects/tool-caddy/out/) | prototype, not printed | | | numbers owner-stated, not calipered (README) |
| [workshop-relay-box](projects/workshop-relay-box/) · [out](projects/workshop-relay-box/out/) | first draft, not printed | | | not ready to print (README) |
| [spool-dry-box](projects/spool-dry-box/) · [out](projects/spool-dry-box/out/) | draft, not cut | | | six acrylic panels, nothing to print; waits on spool count and sheet, then tape numbers (README) |

## Watched jobs

What `shop watch` saw at each watched job's end and just after, newest first, the last 10: the printer's own word and the camera's last frame. A model's reading of that frame is marked as one; no person has looked at the part yet.

- 2026-12-18 07:52, rear-exhaust-adapter-bracket-lid-door-asa.gcode: the printer said the job was complete (2h04 printing, 18.6 m of filament); ASA, epoxy plate, soaked 24 min first. The parts sat on the bed's front edge, out of the camera's view, so no frame shows them; not yet looked at by the user.
- 2026-12-18 04:53, Orca YOLO Flow Calibration - ASA-CF_spool.gcode: the printer went to standby with no job loaded at layer 0. No fault in the 10 min watched after the end. Bed at Z 5.0 mm. No final frame: the camera gave none.
- 2026-12-11 03:57, rear-exhaust-hinge-test-asa.gcode: the printer said the job was complete at layer 306. No fault in the 10 min watched after the end. Bed at Z 173.0 mm. Final frame after layer 306: /home/solace/.local/state/print-watch/rear-exhaust-hinge-test-asa/final.jpg, not yet looked at.

## Indefinitely deferred

Listed by name only, on one line at the foot of the report; never in a top 5 or a queue.

- imu-tray
- halpi2-endpoint-box
- lux-sensor-mount
- lux-tube-cap
- outside-sensor-pod
- gv30-lux-mount
- small-box-sensors
- segment-display-enclosure
- rudder-angle-sensor
- rudder-sensor-pedestal
