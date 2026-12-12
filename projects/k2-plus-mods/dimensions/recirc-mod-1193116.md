# K2 Plus geometry from the "Chamber Heater Recirc Mod" (Printables 1193116)

A third-party bolt-on for the back of the Creality K2 Plus. Its mating features are read here for what they say about the printer.

## Source, author, licence

| | |
|---|---|
| Model | "Creality K2 Plus Chamber Heater Recirc Mod", Printables model 1193116 |
| Link | `https://www.printables.com/model/1193116-creality-k2-plus-chamber-heater-recirc-mod` (built from the PDF's file name; not opened) |
| Author | zemlin (Printables user name) |
| Published / updated | 23 Feb 2025 / 23 Feb 2025 |
| Licence | Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International (CC BY-NC-SA 4.0) |
| Files read | `heat-duct`, `chute1`, `80mm-fan-spacer`, `90mm-fan-spacer`, `cz2-pin`, each as `.stp` (Creo Parametric export) and `.stl`; the page PDF |

The licence covers the author's files and photo: attribution, no commercial use, derivatives under the same licence. The renders, sections and the copied photo named under Images are derivatives of those files, so they are not in this repo; the numbers below are facts read from them.

Every STL was checked against its STEP: bounding boxes agree to 0.01 and volumes to 0.1 %.

## What the page says (PDF), kept apart from inference

- The stock chamber heater "draws outside air". The mod makes it draw chamber air instead.
- "Remove the exhaust fan on the left port (looking at the back of the machine). It's just a two-wire fan". The right one stays connected.
- "Replace the fan with my 80mm fan spacer. I used the screws that were in the fan."
- "Loosen the purge chute so you can access the top-right screw on the heater fan. Mount the 90mm fan spacer on the back of the heater fan. Tighten up the purge chute."
- "These spacers just tighten up the gap to the back-panel".
- "Using the existing fan-grill holes, mount the u-turn duct on the back panel. I used M2x6 socket head screws. The holes in the duct are 1.5mm in the design and need to be drilled and tapped".
- Two mushroom pins on the duct carry "a purge bucket"; threaded inserts take the pin screws. "There's also a clip on the duct for the CMS cable."
- Update note: on a second K2 "the 90mm fan spacer interfered a bit with the purge chute, so I opened up the clearances around that a bit more"; pushed in, it touched the blades (error CP2519).
- Black parts glass-filled ABS; bucket clear PETG.

The page never says which file is the bucket. `chute1` is the bucket by inference (see its section). No file replaces the stock chute; the mod adds to it.

## Frame used below

Seen from behind the printer: **X right, Y up, Z out of the back panel toward the viewer, origin at the centre of the middle rear port** (the heater's intake fan). The duct's own file is already in this frame (its z = 0 face lies on the panel).

How the other parts were placed in it, all by turns and shifts, none mirrored:

| Part | Placement | Why |
|---|---|---|
| chute1 (bucket) | file x + 41.5, y + 54.25, z + 35 | its two pin seats (49.0 apart) on the duct's two pin bosses (49.0 apart); back wall on the duct's outer face |
| 90mm spacer | file x to X, file y to Z (y = 6.5 at the panel's inner face), file z to -Y | the notch then lies on the fan's top edge, right half, under the hood; the three other quarter-turns put it where no chute is |
| 80mm spacer | same turn, centred X = -104 | four-fold symmetric; any quarter-turn is the same |

## heat-duct

A U-turn duct on the outside of the back panel. It covers the left and middle rear ports so the heater's intake fan (middle) pulls chamber air leaving the left port. A rectangular hood on its upper right stands around the waste chute's exit and carries a 45° floor out to the bucket. PDF: mounted on the back panel by M2 screws in "existing fan-grill holes"; pins for the bucket; clip for the cable. Inference: which lobe is which port (photo: clip at the left end, hood at the right), and that the hood surrounds the chute exit (photo: it sits directly under the "Waste Chute" label).

Faces that meet the printer: the whole z = 0 face (flat on the panel). Nothing on it enters the panel.

| Feature | Value (mm) | How derived | Confidence |
|---|---|---|---|
| Bounding box | 227.26 × 134.25 × 35.0 | STEP | exact |
| Volume | 120,403 mm³ | STEP | exact |
| Port centres | (0, 0) and (-104.0, 0): 104.0 apart, on one horizontal line | axes of the R45 / R48 cylinders | exact |
| Chamber over each port | R45.0 inside (dia 90.0), R48.0 outside, wall 3.0 | STEP cylinders | exact |
| Body | obround 200.0 × 96.0 outside, 194.0 × 90.0 inside; 35.0 deep, 32.0 inside, roof 3.0; R3.0 fillet under the roof, 3.0 × 45° chamfer outside | STEP | exact |
| Passage between the ports | 90.0 wide × 32.0 deep, about 2876 mm² | from the above | exact |
| Mounting holes | 6 × dia 1.5, blind, 32.0 deep from the panel face, in R3.0 bosses inside the chamber | STEP cylinders R0.75 | exact |
| Mounting hole positions | (0, ±41.5), (41.5, 0), (-104, ±41.5), (-145.5, 0): each 41.5 from its port centre, at 12, 3, 6 o'clock of the middle port and 12, 6, 9 o'clock of the left | STEP | exact |
| Hood, inside | 40.0 wide: X 20.5 to 60.5; roof underside Y 84.25 | STEP planes | exact |
| Hood, outside | 44.0 wide: X 18.5 to 62.5; top Y 86.25; walls 2.0 | STEP planes | exact |
| Hood centre line | X 40.5 | midpoint of the walls | exact |
| Hood floor | 45°, 2.0 thick; top surface Y + Z = 44.25, from (Z 0, Y 44.25) to (Z 35, Y 9.25); underside meets the panel at Y 41.42; slope length 49.5 | STEP planes, normals (0, 0.7071, 0.7071) | exact |
| Hood mouth at the panel face | 40.0 × 40.0 (Y 44.25 to 84.25) | from the above | exact |
| Hood exit at Z 35 | 40.0 × 75.0 (Y 9.25 to 84.25) | from the above | exact |
| Pin bosses | 2 × R4.5 at (16.0, 54.25) and (65.0, 54.25): 49.0 apart, 24.5 either side of the hood centre line | STEP | exact |
| Pin boss holes | dia 4.0 through the full 35.0, 0.75 × 45° chamfer at the outer end | STEP | exact |
| Cable clip | at the left end on Y = 0: a tab 12.0 wide standing 5.76 out from the wall, to X -157.76; underside 5.0 off the panel, a lip down to 4.5 at its outer end, R2.0 fillet where it meets the wall; the slot under it is 5.0 high and about 4.8 wide | STEP planes, torus r 2.0 | exact |

Pictures: `render-heat-duct.png`, `plot-heat-duct-panel-face.png`, `plot-hood-side-section.png`.

## chute1 (the purge bucket)

Not a chute. A tall open-topped box that hangs on the two pins, its back wall against the duct's outer face, catching what slides off the hood floor. It adds to the stock chute; it replaces nothing. Inference, on three matches: pin seats 49.0 apart (duct bosses 49.0 apart); back-wall window 40.0 wide (hood 40.0 inside) and, once hung, spanning the same X 20.5 to 60.5; top edge at Y 86.25 once hung (hood top 86.25). The PDF's "purge bucket ... clear PETG" names no file.

Faces that meet the printer: none. It touches only the pins and the duct.

| Feature | Value (mm) | How derived | Confidence |
|---|---|---|---|
| Bounding box | 75.0 wide × 250.0 tall × 100.0 deep | STEP | exact |
| Volume | 134,576 mm³ | STEP | exact |
| Walls | back wall 2.4; sides, front and floor 1.5 | STEP planes | exact |
| Inside section | 72.0 × 96.1, front corners R13.5 (R15.0 outside); 6841 mm² | STEP | exact |
| Mouth | whole top open: flat for 27.57 from the back wall, R30.0 arc, then cut at 45° down to the front wall's lip 60.0 below the top; front wall 190.0 tall | STEP (plane Y + Z = 72.0 in the file, cylinder R30) | exact |
| Capacity to the front lip | about 1.29 litres | 6841 mm² × 188.5 | computed |
| Pin seats | 2 × R3.875 (slot 7.75 wide) at file (23.5, 0) and (-25.5, 0): 49.0 apart; entry arcs R6.0 centred 9.0 lower | STEP cylinders | exact |
| Back-wall opening | one cut-out: upper part 56.75 wide between the seats, lower window 40.0 wide × 32.0 tall; 50.875 tall over all; bottom edge chamfered 45° | STEP planes | exact |
| Opening centre line | file x = -1.0 (the file's origin is 1.0 off it) | midpoint | exact |
| Hung position on the printer | X 3.0 to 78.0, Y -163.75 to 86.25, Z 35 to 135; seats 0.25 lower on the pin stems | placement above | inferred, high |
| Window against the hood | window bottom edge Y 9.25 = end of the hood floor; window top Y 58.1 | placement above | inferred, high |

Pictures: `render-chute1.png`, `plot-chute1-bucket.png`, `plot-hood-side-section.png`.

## 80mm-fan-spacer

A hollow square tube that takes the place of the left exhaust fan (PDF), held by "the screws that were in the fan". It closes the gap between where that fan was screwed and the back panel (PDF: "tighten up the gap to the back-panel").

Faces that meet the printer, by inference: the y = 0 face (3.0 plate with the four screw holes) sits where the fan sat; the y = 34 rim faces the panel's inner side. The four pockets in the rim are why: they sit exactly at the duct's screw points.

| Feature | Value (mm) | How derived | Confidence |
|---|---|---|---|
| Bounding box | 80.0 × 80.0 × 34.0 | STEP | exact |
| Volume | 16,951 mm³ | STEP | exact |
| Outline | 80.0 square, corners R2.8, wall 0.9 (78.2 inside) | STEP | exact |
| Screw holes | 4 × dia 3.5 at (±35.75, ±35.75): 71.5 pitch; through 20.0 (3.0 plate plus corner bosses) | STEP cylinders R1.75 | exact |
| Corner bosses | top at 20.0; inner faces on dia 92.62 | STEP | exact |
| Opening in the plate | 75.2 square cut by a dia 89.62 circle | STEP | exact |
| Rim pockets | 4 domes centred 41.5 from the axis at 12, 3, 6, 9 o'clock; about dia 8.0 inside, about 5.7 deep from the rim; the wall bends inward round each | STEP (cylinders R4.0 / R4.8, cones, tori) | exact; depth read to 0.2 |

Pictures: `render-80mm-fan-spacer.png`, `plot-80mm-fan-spacer.png`.

## 90mm-fan-spacer

A thin square frame mounted "on the back of the heater fan" (PDF), between that fan and the back panel. Updated once to clear the purge chute (PDF).

Faces that meet the printer, by inference: the y = 0 face (1.0 plate, four screw holes) lies on the fan; the y = 6.5 rim faces the panel's inner side (same pockets as the 80mm spacer). One edge is cut back for the stock chute.

| Feature | Value (mm) | How derived | Confidence |
|---|---|---|---|
| Bounding box | 94.6 × 94.6 × 6.5 (90.0 square without the pocket bulges) | STEP | exact |
| Volume | 2,756 mm³ | STEP | exact |
| Outline | 90.0 square, corners R2.8, wall 0.9 (88.2 inside), 6.5 tall | STEP | exact |
| Screw holes | 4 × dia 3.5 at (±41.25, ±41.25): 82.5 pitch; through the 1.0 plate | STEP cylinders R1.75 | exact |
| Opening in the plate | 85.2 square, corners cut by a dia 106.17 circle | STEP | exact |
| Rim pockets | 4 domes centred 41.5 from the axis at 12, 3, 6, 9 o'clock; about dia 10.0 inside, about 4.8 deep from the rim; the wall bulges outward round each, to 47.3 | STEP (cylinders R5.0 / R5.8, cones, tori) | exact; depth read to 0.2 |
| Chute notch, extent | along one edge from 11.5 off the centre line to the corner at 45.0: 33.5 long | STEP planes x = 11.5 (outside), 10.7 (inside) | exact |
| Chute notch, section | the wall stands 2.5 tall, then leans inward at 45°, 0.64 thick, reaching 41.0 from the centre at the rim instead of 45.0 | STEP planes, normals (0, ±0.7071, ∓0.7071) | exact |
| Notch corner | that corner is 5.3 tall, not 6.5, with a R2.85 pocket round its screw hole | STEP | exact |
| Notch on the printer | fan's top edge, from X 11.5 to its right corner at X 45, seen from behind | placement above | inferred, high |

Pictures: `render-90mm-fan-spacer.png`, `plot-90mm-fan-spacer.png`, `plot-hood-side-section.png`.

## cz2-pin

A mushroom pin, one on each duct boss, for the bucket to hang on. PDF: the author's are aluminium, screwed into threaded inserts; "printed ones should work fine".

| Feature | Value (mm) | How derived | Confidence |
|---|---|---|---|
| Bounding box | dia 11.0 × 4.4 | STEP | exact |
| Volume | 214.9 mm³ | STEP | exact |
| Stem | dia 7.25 × 2.6 (bucket wall 2.4, slot 7.75) | STEP | exact |
| Head | dia 11.0, 1.8 thick, 0.25 × 45° chamfers | STEP | exact |
| Screw hole | dia 3.25 through, 90° countersink to dia 7.0 at the head (M3 flat head) | STEP cylinder R1.625, cone 45° | exact |

Pictures: `render-cz2-pin.png`, `plot-cz2-pin.png`.

## What this implies about the printer itself

Everything in this table is inferred. The mod was drawn to fit by someone who had the printer; none of it was measured on a K2 Plus here.

| Feature | Value (mm) | How derived | Confidence |
|---|---|---|---|
| Rear ports, left and middle | centres on one horizontal line, 104.0 apart | duct lobes | high; the author's round number, good to perhaps ±0.3 |
| Which port is which, seen from behind | left: exhaust fan (two-wire); middle: chamber heater's intake fan; right: second exhaust fan | PDF | high |
| Round grille over each port | no larger than about dia 90 | duct chamber dia 90.0, concentric | medium; an upper bound the author chose |
| Grille holes that pass an M2 screw | at 41.5 from the port centre on the horizontal and vertical through it; six used (12, 3, 6 o'clock middle; 12, 6, 9 o'clock left) | duct holes; PDF "existing fan-grill holes" | high for the six; medium for the other two; right port unknown |
| Something to clear at those same points inside the panel | a dome dia 8 to 10, about 5 deep, in both spacers | spacer pockets | medium that it is only the M2 screw heads; a boss on the panel would look the same |
| Heater intake fan | square frame of the 90 / 92 class, four holes on 82.5 pitch, screws up to dia 3.5, heads toward the back panel | 90mm spacer | high for the pitch; medium for the rest |
| Gap, heater fan's rear face to the panel's inner face | about 6.5 | spacer height; PDF "tighten up the gap" | medium |
| Left exhaust fan | 80 square, four holes on 71.5 pitch | 80mm spacer; PDF "used the screws that were in the fan" | high |
| Depth, exhaust fan's seat to the panel's inner face | about 34 | spacer height | medium |
| Exhaust fan thickness | 20, perhaps 25 | the fan's own screws now pass 20.0 of boss | low |
| Waste chute exit on the panel | centre about 40.5 right of the middle port's centre | hood centre line | medium; assumes the hood is centred on the exit |
| Waste chute exit, clear mouth | about 40 wide; about 44.25 to 84.25 above the fan centre line | hood inside | medium; the hood may be drawn inside or outside the real edge |
| Stock exit is about flush with the panel | no spout standing out | the hood's own floor starts at the panel face | low |
| Stock chute inside the machine | crosses the heater fan's top edge from 11.5 right of the fan centre to past its right corner, and covers that fan's top-right screw at (41.25, 41.25) | spacer notch; PDF "loosen the purge chute so you can access the top-right screw" | high that it crosses there; medium for 11.5 |
| Stock chute's lowest point at the panel's inner face | no lower than about 41 above the fan centre line, and rising at least 1 in 1 for the first 4 inboard | spacer notch section | medium; it is the room the author left, not the chute |
| Panel around the two ports and the exit | flat: the duct's 200 × 96 rim and the hood walls sit on it | flat z = 0 face; photo | medium |
| A cable up to about 4.5 across runs down the panel | about 154 left of the middle port's centre | slot under the clip; PDF "clip ... for the CMS cable"; photo | low for the position: the clip may have moved it |

### The prior beliefs, tested

| Prior belief | This mod | Verdict |
|---|---|---|
| Three round grilles, dia 90 | two ports, chamber dia 90.0 over each; the third is in the author's photo, right of the hood, untouched | agrees for two; third not tested |
| Grille pitch 103.85 on one horizontal line | 104.0, one horizontal line | agrees within 0.15; the mod cannot tell 103.85 from 104.0 |
| Chute opening about 46 wide × 42 tall | hood mouth 40.0 × 40.0 inside; 44.0 wide outside, 44.83 tall (41.42 to 86.25) | disagrees by 6 and 2 if the hood was drawn to the opening; fits if 46 × 42 is the panel cut-out and about 40 the clear mouth. Not settled here |
| Opening's bottom edge 43.4 above the fan centre line | hood floor edge 44.25; floor underside 41.42; spacer notch 41.0 | agrees within 0.85 |
| Opening right of the middle fan, seen from behind | hood centre 40.5 right of the middle port's centre | agrees, and adds the number |
| Two M3 chute-cover screws 50.95 to 51 apart, 23.65 above the opening's bottom | no feature of the mod sits on them. Its own two bosses are 49.0 apart and 54.25 above the fan line (10.0 above the floor edge): pins for the bucket, a different thing. The 44.0 hood does pass between two dia 5.5 heads 51 apart, 0.75 to spare each side, if they are centred on it | not tested; nothing contradicts |

### What these files do not answer

- The chamber heater's outlet. The mod touches only its intake, at the middle rear port.
- The stock chute's passage: section, slope, length, entry. Only where it crosses the heater fan and where it leaves.
- The right port's position, the panel's thickness, the grille's hole pattern beyond the six holes used.
- The stock exit's own edge: the hood is the author's outline, not the printer's.

## Images

All light on dark. Amber numbers are exact from STEP; green dashes are inferred about the printer; blue dots are the prior beliefs.

| File | Caption |
|---|---|
| `photo-author-installed.png` | The author's photo from the Printables page (CC BY-NC-SA 4.0, zemlin): duct over the left and middle ports, hood under the "Waste Chute" label, pins either side, right grille behind |
| `render-heat-duct.png` | heat-duct, four views; lower left shows the panel face with its six bosses and the hood's 40 × 40 mouth |
| `render-chute1.png` | chute1, the bucket, four views; the back-wall cut-out with its two pin seats |
| `render-80mm-fan-spacer.png` | 80mm-fan-spacer, four views; corner bosses and rim pockets |
| `render-90mm-fan-spacer.png` | 90mm-fan-spacer, four views; the chute notch on one edge |
| `render-cz2-pin.png` | cz2-pin, four views |
| `plot-heat-duct-panel-face.png` | heat-duct's face against the panel, dimensioned, with the prior opening, screws and right grille overlaid |
| `plot-hood-side-section.png` | Side section through the hood: 45° floor, bucket wall and window beyond it, the 90mm spacer's notch inside the panel |
| `plot-chute1-bucket.png` | Bucket: back wall with cut-out, side section with the mouth profile, plan section |
| `plot-80mm-fan-spacer.png` | 80mm spacer: mount face, rim section with the 41.5 pockets, side section |
| `plot-90mm-fan-spacer.png` | 90mm spacer: fan face, rim section with the notch, section through the notch |
| `plot-cz2-pin.png` | Pin, section through its axis |
| `plot-implied-back-panel.png` | The back panel as the mod implies it, seen from behind: ports, fan frames, screw points, chute exit, against the prior beliefs |

## Method

- `dump.py` lists every STEP face (plane, cylinder, cone, torus) with its exact parameters; `dump-<part>.txt` are its outputs, and every "exact" number above is read from them.
- `render.py` renders the STLs and prints the STL-against-STEP check. `plots.py` draws the sections (outlines cut from the STLs; the numbers written on them are the STEP values).
- `run.sh <script> <args>` runs one with the workshop's uv project, `python -I`. `pdf.txt` is the page text.
