# calibration

First real project. Measures the fit numbers in `AGENTS.md` so nothing ships on
a guess. Two halves: a printer tolerance test and a laser kerf test.

## Part 1: K2 Plus tolerance print (ASA)

One build plate, printed in ASA in the model orientation:
`out/calibration_scad.3mf` from `model.scad`. Every hole and peg is debossed
with its modelled diameter.

![tolerance print](out/calibration_scad.png)

| Body | Feature | Range | Purpose |
|---|---|---|---|
| Hole plate, 84 x 74 x 5 mm | 31 through holes | 3.0 to 6.0 mm in 0.1 steps | Which modelled diameter yields which real bore |
| Hole plate | Slot | 10.0 x 40 mm | Horizontal expansion on an inside edge |
| Gauge bar | Outer width | 10.0 x 40 x 5 mm | Horizontal expansion on an outside edge; also tries the slot |
| 31 peg tabs, 9 x 13 x 2 mm | Peg standing 8 mm, 0.4 mm lead-in | Same as the holes | Press fit against the holes |

Slicer: X-Y hole and contour compensation and elephant-foot compensation at
0 for this print, or the numbers measure the slicer, not the printer. Note
the nozzle fitted (equipment.md: it changes). Measure bores mid-depth, away
from the first layer.

| Measured | How | Fills AGENTS.md row |
|---|---|---|
| Real bore of every hole | Caliper or pin gauge; smallest hole a nominal M3/M4/M5 shank passes freely | K2 Plus hole clearance (ASA) |
| Which peg holds in which hole by hand pressure | Trial | K2 Plus press fit |
| Slot width and plate outer dimensions against model | Caliper | K2 Plus horizontal expansion |

## Part 2: K40 kerf cut, per material

A comb of slots and a measured square per material.

| Material | Measured | Fills AGENTS.md row |
|---|---|---|
| 3 mm ply | Square outer size minus model, and slot width minus model, both halved | K40 kerf, 3 mm ply |
| 3 mm acrylic | Same | K40 kerf, 3 mm acrylic |

The K40 half is a live session: the user runs it from the workshop Mac in
LightBurn, reads back caliper numbers, and the agent fills the table.
Card 1793768721f8cb0073.

## Not in this project

Router end-mill runout waits for a dial indicator and a known-good collet.

## Part 3: flow ratio, per filament

`flow_ratio.py` writes `out/flow_ratio_<material>.gcode`: 13 solid tiles, flow 0.88 to 1.00, started over
Moonraker without the slicer. Each tile has a front tab with its flow x100 raised on it (90 = 0.90, 100 = 1.00), so tiles can be sorted off the bed; top view in `out/flow_ratio_<material>.png`.
The smoothest top with no gaps between lines is the filament profile's flow ratio.

![flow ratio map](out/flow_ratio_ASA-CF.png)

## Part 4: melt rate (max volumetric speed), per filament

`max_flow.py` writes `out/max_flow_<material>.gcode`: one single-wall loop 200 x 60 mm, 26 mm tall, started over
Moonraker without the slicer. Every 1.5 mm of height the hot end is asked for 2 mm³/s more, 8 at the bottom to 40 at
the top (the K2 Plus's rated figure, for ABS at 280 °C). The front wall's columns each stop at the top of one band,
shortest on the left; the back wall is plain. The last band whose wall is still glossy, full width and unbroken is
the limit; the filament profile's max volumetric speed goes a little under it.

![melt-rate bands](out/max_flow_PETG.png)

| Filament | Printed | Clean to | Marginal | Failed | Profile max volumetric speed |
|---|---|---|---|---|---|
| PETG, Generic PETG @K2 Plus (250 °C, fan 80, flow 0.95), spool | 2026-11-25 read | 24 mm³/s (column 9) | 26 (column 10, faint flaws) | 28 (column 11) | 24 mm³/s, the owner's preset (was the preset's 16) |

Overhangs: none; the columns grow from the bed.

## Part 5: shaper, first layer, pressure advance and ASA flow, with one sheet

Four jobs and one page to write on: [out/reading_sheet.pdf](out/reading_sheet.pdf). None has been printed yet.

![reading sheet](out/reading_sheet.png)

| Order | Job in `out/` | Moves only, computed | Plastic, computed | The reading goes to |
|---|---|---|---|---|
| 1 | `input_shaper.gcode` | not computed | none | here; AGENTS.md's fit table has no shaper row yet, add one with its source |
| 2 | `first_layer_ASA.gcode` | 14 min | 3.0 g | here |
| 3 | `pressure_advance_ASA.gcode` (also `_ASA-CF`) | 10 min | 2.7 g | here and `profiles/asa.json`; AGENTS.md's fit table has no advance row yet, add one with its source |
| 4 | `flow_ratio_ASA.gcode` | 34 min | 11.5 g | here and `profiles/asa.json`, as Part 4 did for PETG |

`tuning.py` writes 1 to 3, `flow_ratio.py ASA` writes 4, `reading_sheet.py` the page. The ASA jobs pass
`MATERIAL=` and `CHAMBER_TEMP=`, so the printer soaks its chamber first. A pressure advance reading reaches a print
only once the profile turns `enable_pressure_advance` on; today it is off and every print uses the printer's 0.038.

Started with auto-levelling on, job 1 first heats the bed to 50 °C and probes it, about 10 minutes (from the cold-start
timing in [printer-notes.md](../k2-plus-mods/printer-notes.md)); the file then turns the heaters off and shakes. It measures and saves nothing, unlike the printer's own `INPUTSHAPER` macro, which overwrites the saved shaper.
It leaves `/tmp/resonances_x_workshop.csv` and `_y_` on the printer; copy them off before a restart.
