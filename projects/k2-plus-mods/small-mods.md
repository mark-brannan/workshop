# K2 Plus small mods

What was found on 2026-11-29 for the small convenience mods, one section per mod.
Listing facts were read from each site by a search agent; nothing here is tried on this printer unless it says measured.
The owner's words are marked (owner). The rear exhaust has its own doc: [rear-exhaust.md](rear-exhaust.md).
The owner's Printables collection of K2 Plus models found interesting: [K2 Plus](https://www.printables.com/@Solace_2202014/collections/2957226) (76 models on 2026-11-30, no nozzle wiper among them).

Why these matter: the printer's screen log holds 30 CFS errors since 2026-11-16. 25 are feed blockages
(`key835`, `key836`, slot 1A) on 16 and 17 Nov; 5 are `key852` between 18 and 25 Nov. The blockage was never fixed;
jobs have run from the spool since.

## Every mod, where it stands

Times and grams are OrcaSlicer's estimate, Generic ASA, 0.20 Strength (2026-12-01).

| Mod | Link | Here | Next |
|---|---|---|---|
| Nozzle wiper | [k2-nozzle-wiper](../k2-nozzle-wiper/README.md) | own design; printed 2026-12-13 (`k2-wiper-bare`, ASA, 33 min), on the printer; the owner (2026-12-15): the brush holder's cleats "didn't hold and it droops down worse than before" | redraw: "a small recess on the brush holder near where the screw heads are likely to be" (owner, 2026-12-15) |
| Bowden strain add-on | [1208583](https://www.printables.com/model/1208583) | printed 2026-12-05, ASA, with the nozzle wiper; fit untested | the owner's read of the part, then the fit on the extruder; drill the tube hole if tight |
| Vertical buffer mount | [1877354](https://www.printables.com/model/1877354) | [printed 2026-12-11](../k2-clip-in-filament-buffer-side-mount/README.md), ASA, holes-behind variant; not yet looked at by the owner | |
| Chain cover, tube holder | [1211984](https://www.printables.com/model/1211984) | [plate sliced](../k2-chain-cover/README.md), ASA, breakaway fins under both 24° flanks, 45 min, 10.2 g; not printed | print it: the print is the fit test |
| Drag chain link | [k2-drag-chain-link](../k2-drag-chain-link/README.md) | printed, ASA-CF | fit on the chain |
| Y (one of three, or our own mix) | [1109060](https://www.printables.com/model/1109060) splitter, [1166317](https://www.printables.com/model/1166317) coupling, [1163166](https://www.printables.com/model/1163166) union | our own Y (owner, 2026-12-01); [3MF built](../k2-plus-y/README.md), two variants; `k2-plus-y_scad.gcode` printed 2026-12-04; the owner (2026-12-05): "it needs a fit check and maybe some refinement or mirroring" | Was: print both, try them when the fittings come. Was: model it: 1166317's paths (one straight 2.5 mm bore, one gently curved leg) with M10 threaded sockets for PC4-M10, spool on the straight leg. Why, from the cut meshes: 1109060 bends both legs ~8.5° into a 10 x 5 mm funnel (TPU would buckle); 1166317 has press-fit 8.5 mm sockets and its "Screw Adapter" is an unthreaded 6 mm stub. 1163166 "would probably conflict with the CFS buffer" on the spool holder holes (owner) |
| Clip-in buffer holder | [1316387](https://www.printables.com/model/1316387) | not started | stock mid-rear; needs supports |
| PTFE swingarm | [1304825](https://www.printables.com/model/1304825) | not started | needs a lid riser, spring, M3/M4 hardware |
| Extruder tube guide | [1431354](https://www.printables.com/model/1431354) | not started | needs a 50 mm+ riser |
| Re-routed chain | [MakerWorld 2621446](https://makerworld.com/en/models/2621446) | not started | a longer chain; a bigger job |
| Nozzle camera | [1268383](https://www.printables.com/model/1268383) | mount remix drawn, gauge first: [k2-nozzle-cam-mount](../k2-nozzle-cam-mount/README.md) | USB endoscope, Pi; M2.6 hardware |
| Rear exhaust | [rear-exhaust.md](rear-exhaust.md) | test pieces printed 2026-12-08, 12-10, 12-11; shell printed 2026-12-17; adapter-bracket-lid-door plate printed 2026-12-18 (not yet looked at by the owner); cone-hinge test fit "a decent fit" (owner, 2026-12-16) | |
| Spool dry box | below | [drafted](../spool-dry-box/README.md), clear acrylic, sizes as inputs, mostly guessed; not for cutting yet | the owner's choice of spool count and sheet, then photos and the beam's size |

## Nozzle wiper

- Wanted (owner): a PTFE tube, Bambu style, with a brass brush; no metal plate. On hand: cheap plastic-handled
  brass brushes to cut up, plenty of PTFE tube, one spare new Creality wiper assembly.
- The printer's wipe move, read from `box.cfg`: X160 to X170 at Y374 (`clean_pos_left_x`, `clean_pos_right_x`,
  `clean_pos_middle_y`). Recorded 2026-12-01 (`BOX_NOZZLE_CLEAN`, `record_toolhead.py`): two radius-4 circles, centred
  X167 then X163 at Y374 (X159–171, Y370–378), at 200 mm/s; then three swings X160→133 at Y378 over the chute; Z 10.2 throughout
  (`out/2026-12-01-box-nozzle-clean.png`).
- Stock pad interface, measured from the holder mesh in Printables 1790982 ("Creality K2 silicone wiper"; whether
  the Plus pad is the same is unverified): recess 18.4 x 12.7 x 1.0, two 4.5 holes 5.55 apart, an 11.5 x 6.0
  stadium pocket between.
- Not yet in hand: the spare assembly's own shape. One photo from above with calipers on pad length, width and
  height above its base.

| Published | What it is | Why not as is |
|---|---|---|
| [Creality Cloud brass wiper mod](https://www.crealitycloud.com/model-detail/k2-plus-brass-wiper-mod) | brush cut in half; a "no cut" version clips on the stock wiper; 2-3 g | brush only, no tube |
| [Extended brush remix](https://www.crealitycloud.com/model-detail/k2-plus-brass-wiper-remix-extended-brush-version) | long bristles; optional `clean_pos_right_x` 170 to 178 | brush only |
| [Wiping brass brush upgrade](https://www.crealitycloud.com/model-detail/k2-plus-wiping-brass-brush-upgrade) | the owner's example | paid; metal plate |
| [MakerWorld 1292657](https://makerworld.com/en/models/1292657) | takes the bought Bambu X1/P1 wiper | that wiper has a metal bracket (unverified) |
| [Printables 1739044](https://www.printables.com/model/1739044) | all-printed spring with a PTFE tube | for the K2 mount; fit on the Plus unverified |
| [MakerWorld 1325172](https://makerworld.com/en/models/1325172) | 1292657 recut for the thick-wall chute; stock screws, no nuts | STL only; takes the Bambu wiper |
| [MakerWorld 1730682](https://makerworld.com/en/models/1730682) | 1292657 with a wider saddle and the holes flipped | STL only; takes the Bambu wiper |
| [Creality Cloud PTFE wiper](https://www.crealitycloud.com/model-detail/k2-plus-nozzle-wiper-no-support) | mostly printed, PTFE tube on an M2x20; a second version for the thick wall | no brush; thick-wall file not confirmed present |

Read from those pages on 2026-11-30, none measured:

- The K2 Plus chute has two revisions. Earlier: a thinner wall, through bolts, the wiper brings its own M3 nuts. Newer: a
  thicker wall ("3,7mm thick wall", one seller; "wider gap, 3.5mm", one commenter) with nuts or inserts in the chute, stock
  screws reused. Every chute-mounted wiper found was recut for the newer one.
- No page states a hole spacing. 1292657 carries a STEP (`K2 Wiper Replacement v2.step`, 69 kB, thin-wall chute), not downloaded.
- Two users of 1292657 found the wiper too near the nozzle and it melted; one user of 1730682 on a newer printer made it 3 taller.
- Creality sells one wiper kit for the K2 Plus and another for the K2 and K2 Pro: the standard K2 mount is likely not the Plus's.

## Tube into the toolhead

- Wanted (owner): the long arc over the small add-on. ASA-CF has broken inside the tube at least once. The
  drag-chain clips tried earlier pinched the tube.
- No published long arc works without a lid riser.

| Published | Needs | Notes |
|---|---|---|
| [PTFE swingarm, 1304825](https://www.printables.com/model/1304825-k2-plus-ptfe-swingarm) | a flat-walled lid riser drilled for M3 and for the tube; 3 M3x15, 2 M4x10, 1 M4x30 and nylock, a 9/32 in x 2 in spring, M4 tap, glue | at least 14.5 in of tube from the arm to the extruder; the long arm crept at chamber temperature, so the author added a short one; untested with a CFS |
| [Bowden strain add-on v2, 1208583](https://www.printables.com/model/1208583-creality-k2-plus-add-on-to-prevent-extruder-bowden) | nothing | small; tube hole prints tight; 11 makes |
| [Chain cover with tube holder, 1211984](https://www.printables.com/model/1211984-creality-k2-plus-cable-chain-cover-with-tube-holde) | stock screws | replaces the stock cover |
| [Extruder tube guide, 1431354](https://www.printables.com/model/1431354) | author advises a riser of 50 mm or more | |
| [Re-routed chain, MakerWorld 2621446](https://makerworld.com/en/models/2621446) | no riser | a longer chain with a feed-tube bracket; "K2 series"; a bigger job |

## Filament buffer and Y union

- Wanted (owner): the buffer in a snap-in, snap-out holder at the left rear, which is easier to reach than the
  middle of the back; a Y so the CFS and the spool both stay connected. New clear PTFE is fine.
- The side spool holder is off the printer (see Spool dry box), so its two M4 holes are free.
- No published mount is verified as left rear.

| Published | Where | Notes |
|---|---|---|
| [Clip-in buffer holder, 1316387](https://www.printables.com/model/1316387-k2-plus-cfs-filament-buffer-holder) | stock mid-rear, the buffer's own screws | six fingers, no tools; needs supports; 120 x 41 x 33.3, 31.9 cm3 |
| [Vertical buffer mount, 1877354](https://www.printables.com/model/1877354-k2-plus-vertical-filament-buffer-spool-holder-moun) | rear panel, rear-right corner seen from the front, on the spool holder bracket's two screws (M4x12) | the same clip; whether it works with the spool holder removed is not stated; 60.9 x 33.3 x 120, 40.4 cm3 |
| [Y splitter, 1109060](https://www.printables.com/model/1109060-creality-k2-plus-cfs-y-splitter) | cut into the tube feeding the printer inlet | 3 PC4-M10; one bumpy-junction report; 1508 downloads |
| [Y coupling, 1166317](https://www.printables.com/model/1166317-k2-plus-cfs-y-coupling) | replaces the rear tube coupling; CFS below, spool above | press-in fittings popped out twice, one cracked; prints upright |
| [2-into-1 union, 1163166](https://www.printables.com/model/1163166-k2-plus-k1-max-cfsk2-pro-2-into-1-accessory-filame) | not stated | PC4-M10 or PC4-M6; one buffer spring bound until the tube got a loop |

The Y is plumbing only. The screen switches CFS printing back on when idle and after a Klipper restart
([printer-notes.md](printer-notes.md)).

## Spool dry box

- The spool is the default feed and hangs in open air; ASA-CF is on it now, PETG sat on it a week or more.
- The space (owner): the printer sits on an HDPE sheet on cabinet slides and slides out of a narrow bay. A stud is
  hard against the left. On the right a building post leaves too little room for the spool holder, so the holder
  is on a wall beam nearby, the only place it fit. The owner sees no good way to put a box on the HDPE: it would
  need a long tube run up and around the back.
- Wanted (owner): a custom-sized clear acrylic box, solvent welded, in place of a food container. The reusable
  desiccant is on hand.
- Nothing published is for the K2 Plus spool holder. Generic: [cereal-container box, 1261482](https://www.printables.com/model/1261482-upside-down-praki-cereal-container-dry-box-version).
- Drafted on guesses: [spool-dry-box](../spool-dry-box/README.md). Still needed before cutting: photos of the holder on
  its beam and of the tube's run with the printer in and out; the beam's width and depth; the free space around the spool.

## Runout on spool jobs

- The toolhead's own sensor read "filament detected" during an ASA-CF spool job on 2026-11-29 (measured,
  `shop printer`). It read empty once with PETG loaded (2026-11-18, [printer-notes.md](printer-notes.md)).
- `shop watch` used to switch that sensor off for a spool job, so a spool that ran out printed air.
  Since 2026-12-03 it switches it on (`SET_FILAMENT_SENSOR SENSOR=filament_sensor ENABLE=1`, `src/shop/printwatch.py`),
  explicitly, since an earlier job may have left it off.
- Untested: whether a runout pauses cleanly with CFS printing off. The risk of leaving it on is a false pause.
  The test: a short strand from the spool into a small job, watched until the strand runs out.

## Nozzle camera

[Mount, 1268383](https://www.printables.com/model/1268383-k2-plus-nozzle-camera-mount): a USB endoscope with its head off the
board, viewed on a Raspberry Pi running Motion; M2.6x20 screws and Y-axis spacers ("You will break your door glass
if you don't"); no shroud fits; the author trimmed the extruder.

- Camera seat, measured from the no-Cartographer V2 mesh (2026-12-04): a half-round cradle open underneath, about
  16 across at its middle, flaring to about 18 at its mouth; the head is held by foam tape, not a bore. Built for the
  author's autofocus endoscope; the author says a fixed-focus camera sits too close to focus.
- On hand: a USB endoscope with a 5.5 head (owner, 2026-12-04). It would lie loose in the cradle, about 5 clear each
  side; it needs a sleeve or its own seat. Focus: "Sharp at 3–5 cm" (owner, 2026-12-04); the cradle's distance
  to the nozzle is not yet measured.
- Cradle, from the mesh (2026-12-04): level, on the mount's centreline, looking side-on at the nozzle at nozzle height
  (the author's photos); tapered, about 17.8 across at its mouth to 15 at its back, 11 long. Its mouth is roughly
  10–20 from the nozzle (pencil, an agent's estimate from the mesh): fine for the author's autofocus head, too close
  for one sharp at 3–5 cm.
- Next: adapt the mount itself (owner, 2026-12-04): drawn, no-Cartographer V2 only, bore gauge first:
  [k2-nozzle-cam-mount](../k2-nozzle-cam-mount/README.md). The `nozzle-cam-sleeve` project was an agent's
  substitute, not asked for.

## Drag chain link

Built: [k2-drag-chain-link](../k2-drag-chain-link/README.md). A whole bought chain is listed by one reseller as
205990621, PA66; Creality's own parts list has none (unverified).
