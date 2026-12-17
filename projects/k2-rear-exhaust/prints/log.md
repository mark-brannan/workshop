# Print log: k2-rear-exhaust

## 2026-12-17, k2-rear-exhaust_shell, ASA, about 4 h 20 of printing, finished
- The shell alone, `out/k2-rear-exhaust_shell.gcode`, 126.75 g sliced, 4 h 37 estimate; spool feed, CFS printing off, runout sensor on, epoxy plate, vents closed.
- First start stuck: the soak ended and the bed cooled while a question waited; the job's chamber wait (M191 S50) held the queue with the bed off. E-stopped on the owner's yes, soaked again and started straight after it.
- The spool ran out on layer 145 of 145; the runout sensor paused the job cleanly (spool-holder runout test, passed). The owner reloaded.
- Each RESUME set the nozzle's target to 0; the first resume laid plastic as the nozzle cooled, and the owner saw poor bonding on that layer ("we just didn't have good adhesion between the prior later and new layer"). The second stopped on key111, extrude below minimum temp; the nozzle was set back to 260 by hand each time. Purge at the park position "acting funny", the replacement wiper having problems (owner, 2026-12-17).
- Checkpoint frames through layer 132: walls clean, brim down, nothing moved (agent's reading). Not yet looked at off the plate.

## 2026-12-11, rear-exhaust-hinge-test-asa, ASA, about 2 h, finished
![final frame](2026-12-11_rear-exhaust-hinge-test-asa.jpg)
- Plate `plates/rear-exhaust-hinge-test-asa.plate`: test-plate bracket, shell piece and fin, and one vent lid, the left (owner, 2026-12-11: no more than one copy of the vent lids); outer brim 5; 39.15 g sliced, 1 h 55.
- Bed look before start: UNSURE (dark frame); started per the rule. Not soaked: bed 90, chamber 51.7 at start.
- Frame (layer 306) shows every part standing, brims down, nothing moved; no stringing seen from this camera.
- Looked at by the owner, said 2026-12-16: "The last print I looked at seemed to have a decent fit."
- The owner, 2026-12-16: "I've printed a test print of this for the brackets, the lid, and the gauge to fit the bracket to the shell." "I have tried the lid. That was the point of the print." "Magnets: tested. Fan opening we have pics and detailed diagrams of the k2 plus now." "We are not testing runout with the CFS, we are testing it with the spool holder only."

## 2026-12-10, probe-holder-exhaust-test-asa (test print and two vent lids, on a plate with the Onefinity probe holder), ASA, 3 h 41, finished
![final frame](2026-12-10_probe-holder-exhaust-test-asa.jpg)
- Plate `plates/probe-holder-exhaust-test-asa.plate`, sliced `plates/out/probe-holder-exhaust-test-asa.gcode` (800212d). On it, from this project: `bracket`, `shell-piece` and `shell-fin`, the test print (left bracket with 45° corner gussets, and the cut-away shell piece with its breakaway fin); `vent-lid-1` and `vent-lid-2`, the gravity vent lids (blind counterweight pilots for M3 x 4, 1.5 mm solid above each). Also on it: `probe-holder` (onefinity-probe-holder).
- K2 Plus, epoxy plate, rear vents closed, spool feed, outer brim 5, 0.2 mm layers. Slicer estimate 96.58 g, 3h54; the printer reports the job complete in 3h41, 306 layers.
- Started 2026-12-10 07:22 PST, finished the same day: about 11:03 by the duration; the exact end time was not observed.
- Not watched: only a [layer 4 frame](2026-12-10_probe-holder-exhaust-test-asa_layer4.jpg) and the frame above, taken after the end, exist.
- Frame, taken after the end (agent's reading, pencil): all five printed parts standing on the bed, nothing visibly detached or strung. Nothing has been taken off the plate, no fit has been tried. Not yet looked at by the user.
- Tried on the bench by the owner, 2026-12-10, a vent lid on the bracket's saddles: "very easy to drop into place but I think just a little too easy to fly up and out of place"; "Even a very gentle but focused blow through pursed lips can flip it up, back and then slipping down into the space between the saddle and the back wall so it is 'locked' upright." The other fits on this print: nothing said yet.

## 2026-12-08, rear-exhaust-test-asa (bracket and shell test piece), ASA, 1 h 18, finished
![last saved frame](2026-12-08_rear-exhaust-test-asa.jpg)
- Plate `plates/rear-exhaust-test-asa.plate`; 31.9 g (ledger).
- Frame at layer 302, the last saved (agent's reading, pencil): the piece standing on its brim, nothing loose seen. Not yet looked at by the user.
