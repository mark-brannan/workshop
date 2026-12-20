# Print log: k2-nozzle-wiper

## 2026-12-13, k2-wiper-bare (mount and holder on two cleats), ASA, 33 min, finished
![final frame](2026-12-13_k2-wiper-bare.jpg)
- Plate `plates/out/k2-wiper-bare.gcode` (a5ad742), re-uploaded: the printer held the 2026-12-09 slice. 8.26 g sliced, 46m07s estimated. Epoxy plate, spool, vents closed; soak PASS at 60 min, chamber 49.0 C. Printer: complete, 33.3 min.
- Checkpoint frames layers 22 to 167 (agent's reading, pencil): both brims flat, both parts clean throughout. Frames missed at layers 46, 49 and 52.
- Frame above grabbed after the job.
- Owner (2026-12-15): "The cleats for the brush holder are not good.  They didn't hold and it droops down worse than before...part of the problem is the screws stick out too much, but also they do not have enough overlapping surface on the upper cleats." Proposed: "a small recess on the brush holder near where the screw heads are likely to be (just below the cleats)".

## 2026-12-09, k2-wiper-bare (French-cleat brush holder, diagonal), ASA, 28 min, finished
![final frame](2026-12-09_k2-wiper-bare.jpg)
- Plate `plates/out/k2-wiper-bare.gcode` (d936aa0): the mount, and the brush holder turned 45° on three fins over one sheet; no S. 6.88 g sliced. Ledger: started 01:15, completed.
- Print-watch kept only the layer 2 frame; the frame above was grabbed after the job, 2026-12-10.
- Frame (agent's reading, pencil): both pieces standing on their brims, still on the plate; loose strands at the brush holder's low left corner and a few on the mount. Not yet looked at by the user.

## 2026-12-08, k2-nozzle-wiper_bare-print (brush 3 mm lower), ASA, ~29 min, finished
![final frame](2026-12-08_k2-nozzle-wiper_bare-print-brush-lowered.jpg)
- Plate `plates/out/k2-wiper-bare.gcode` (4ab90fe): the mount with its brush rail 3.0 lower (tips 2.0 over the crown) and an unchanged S as a spare. Epoxy plate, spool, vents closed; soak PASS at 53 min, chamber 49.2 C; 4.39 g sliced. Start wipe: `box.cfg` circles moved onto the tube (X140-150, Y377) for this print, backup `box.cfg.bak-20261208-wiper`.
- Frames at layers 2 and 10 (agent's reading, pencil): both brims flat, rising clean. Then DONE at layer 100.
- Final frame (agent's reading, pencil): the mount upright, the S flat, both on their brims; nothing loose. Not yet looked at by the user.

## 2026-12-07, k2-nozzle-wiper_bare-print (third try, modelled brims fused to the parts), ASA, ~21 min, finished
![final frame](2026-12-07_k2-nozzle-wiper_bare-print-3.jpg)
- Plate `plates/out/k2-wiper-bare.gcode`: the mount and the S, each in a modelled brim fused to the part; part fan capped at 30%. Epoxy plate (the user washed it with soap and water), spool, vents closed; soaked 11 min, chamber 49 C at start; 4.26 g sliced. Started 03:33 UTC (2026-12-08), complete at layer 100, 1.60 m filament, print time 16.5 min of a 20.6 min job. The user declared the bed clear; `shop bed-clear` read UNSURE (dark plate, faint arc and smudge possible), so the start went on the owner's word.
- Frames at layers 2 and 10 (agent's reading, pencil): both pieces flat on their brims, rising clean, nothing loose. `shop watch next` then came back DONE at layer 100: no frames at layers 12, 20, 27, 35 (the checkpoint stride skipped them again, though the earlier reuse of the frames folder was meant to be fixed in 6787032); the printer's timelapse was not read.
- Final frame (agent's reading, pencil): both pieces standing on their brims, the S (left) flat with its brim and the mount upright (about 20 tall) at right; no spaghetti, nothing loose on the bed. This is the first of the three bare prints to finish with both parts whole. Not yet looked at by the user.

## 2026-12-07, k2-nozzle-wiper_bare-print (reprint), ASA, 17 min printing, failed
![final frame](2026-12-07_k2-nozzle-wiper_bare-print-2.jpg)
- Plate as a1a2887: the mount's modelled brim now hugs its whole outline; the S's still round its hull. Epoxy plate, spool, vents closed; soaked, chamber 49 C at start; 4.23 g sliced. Started 19:31 UTC, reported complete 19:52 at layer 100, 1.59 m filament.
- No checkpoint frames: `shop watch next` reused the first print's frames folder and saw layers 2 and 10 as done (fixed on main, 6787032). Frames read afterwards from the printer's timelapse.
- Layers 12 and 20: both parts on flat brims, rising clean. Layer 27: the left piece's brim lies empty on the bed and the piece sits slid right against the other (seen). Layer 35 on: spaghetti, the piece dragged left and tipped.
  ![layer 27](2026-12-07_k2-nozzle-wiper_bare-print-2_layer27.jpg)
- Agent's reading, pencil, corrected 2026-12-07 from the g-code: the brim was never joined to the part, so nothing tore. The modelled gap 0.1 printed 0.4 mm of air on layer 1 (elephant-foot compensation 0.15 on each side) and 0.1 on layer 2. The S, at −X, not the mount, let go between layers 20 and 27, after its solid slab at layers 12 to 20 on thin layer-1 strips.

## 2026-12-07, k2-nozzle-wiper_bare-print, ASA, ~29 min, failed
![final frame](2026-12-07_k2-nozzle-wiper_bare-print.jpg)
- Plate: the bare mount on its Y 0 end (20 tall) and the S on its back, each in a modelled 6 mm two-layer brim round its shadow's hull, 0.1 off the part, Orca brim off (a4cf20d). Epoxy plate, spool, vents closed; the chamber 48 C after two hours' hold; 4.21 g sliced.
- Footing, bare-mount: height 20.0 mm; mean foot 6.5 mm; ratio 3.1; brim a modelled ring round the shadow's hull, 6 mm, two layers, 0.1 off the part; outline contact hull corners only, 21% (the slice guard run on the 3MF at a4cf20d, [PR 22](https://github.com/mark-brannan/workshop/pull/22)); outcome failed, which part let go first unread.
- Frames at layers 2 and 10: both brims flat, both parts rising clean. The watch's next checkpoint came back DONE at layer 98, so no frame between 10 and 98.
- Final frame: spaghetti over most of the bed; one flat brim outline left at the back right (agent's reading, pencil). Which part let go first, and when, is unread: the printer's timelapse would say.
- Agent's guess, pencil: the mount, 20 tall on a 6.5 mean foot, held by a brim that touched it only at its hull's corners (deck top, shelf end, foot, tail), came loose and was dragged.

## 2026-12-06, k2-wiper-confidence, ASA, 60 min, finished
![final frame](2026-12-06_k2-wiper-confidence.jpg)
- Plate `plates/k2-wiper-confidence.plate` (b1d7e37): mount, brush cartridge tilted 45° on four brimmed fins, brush cartridge upright with its lip over a brimmed block, dovetail gauge (hook slice and rail slice tilted, rail slice upright). Spool dried by the user before loading; epoxy plate, rear vents closed, soak 5 min with the chamber already hot; 19.37 g sliced, 7.32 m used; completed at layer 119 in 1h00m of ~1h13m.
- Frames at layers 2, 10, 38, 64, 68 and 119: every piece on a flat brim, the tilted pieces on standing fins, nothing loose on the bed. The final frame shows two or three loose loops of strand at the near-left foot of the centre piece, read as the upright cartridge (agent's reading, pencil); nothing else visible at this camera's scale.
- Bridges were sliced at 50 mm/s, thick bridges off: the 25 mm/s the user agreed to is not in any saved Orca project `shop slice` reads.
- Not yet looked at by the user.

## 2026-12-05, k2-wiper-bowden-relief, ASA, 40 min, finished
![final frame](2026-12-05_k2-wiper-bowden-relief.jpg)
- Plate `plates/k2-wiper-bowden-relief.plate`: mount, brush cartridge, spring cartridge with lean spring and the new breakaway fins (db49ba6), plus k2-bowden-strain-relief. Epoxy plate, spool, rear vents closed; 13.04 g sliced; completed at layer 114 in 0h40m of ~0h53m.
- Frame at layer 41 shows curly strings on the left group's top (mount / spring area). Final frame shows the mount whole with its screw slots visible, strings on the left part, the brush cartridge clean (agent's reading, pencil).
- The user (2026-12-06, five photos of the plate): "It mostly failed and I can't tell if it is a support issue or perhaps humidity problems with the filament. I'm distrustful of the supports and overall the current design".
- Agent's reading of the photos (pencil): supported shapes printed clean (bowden add-on, its boss, the mount's walls); every tangle sits where a feature starts in mid-air (both cartridges' hook lips, the spring); brim ears with nothing on them and loose strips on the bed, read as fins that left the plate; dashed gaps in the mount's long wall, cause open (moisture or a fouled nozzle).

- Timelapse (the printer's own, 130 frames, read 2026-12-06 by a sub-agent; one crop checked by the session's agent). Seen: a long strip on the brush cartridge curls after layer 16, lifts at one end after layer 17, and lies loose on the bed beside the part after layer 18; the gcode puts the hook lip there at layers 14 to 18, a 4 x 28 strip joined to nothing but its 1.0 footless fin, so the strip is read as the lip with its fin (inferred). Spaghetti follows at that spot from layer 25, heavy 47 to 65. A tangle appears on the spring cartridge at layer 38; the whole cartridge stands tipped and off its place from layer 76 to the end (seen), loose probably from layers 40 to 43 (inferred). Neither fin is ever seen standing. The mount and the bowden add-on show no defect; supported walls look clean. Not visible at about 4.5 px/mm: the fins as such, first-layer adhesion, wall gaps.

## 2026-12-04, k2-nozzle-wiper_gauge-springs, ASA, 34 min, finished
- Epoxy plate, cartridges A and B on one rail; completed 08:51.
- Two start-probe faults (`key22`) on the same file overnight before it ran.
- Frame shows the tall centre part rough and tangled at its top, strings off the left part.
