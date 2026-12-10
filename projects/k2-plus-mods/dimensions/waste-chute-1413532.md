# K2 Plus waste chute, from a third-party replacement (Printables 1413532)

Three meshes of a printable replacement for the K2 Plus purge chute, measured on 2026-12-09.
A replacement's mating faces are a second-hand reading of the printer: pencil, not pen, until a caliper agrees.

| | |
|---|---|
| Model | "K2 plus waste chute replacement", Printables model 1413532 |
| Author | Bumbonen223 |
| Published / updated | 2025-09-13 / 2025-09-13 |
| Licence | Creative Commons Public Domain (Printables' public-domain choice, CC0 1.0): sharing without attribution, remix and commercial use all allowed |
| Files | `waste-chute-exit.stl`, `chute.stl`, `k2-plus-bin.stl` |
| Page text | "requiring six 5x5 mm cube magnets for mounting"; "slots seamlessly into the existing printer frame, ensuring minimal modification"; a round-magnet variant on request |
| Not on the page | assembly steps, screw sizes, any dimension, what each file is. One photo, taken inside the chamber |

Every statement below is tagged by where it comes from:

- **mesh**: measured on the STL.
- **PDF**: the Printables page or its photo.
- **inferred**: my reading of what the mesh means for the printer. Not measured on a printer.

## Frame and precision

Model axes of `waste-chute-exit.stl`, which the tables use unchanged:

| Model axis | On the printer | How known |
|---|---|---|
| +X | toward the rear, out through the back panel | inferred: closed duct and nose at +X, open hopper at -X; PDF photo shows the hopper inside the chamber |
| +Z | up | mesh: the floor falls toward +X |
| -Y | the printer's right, seen from the front | PDF photo: the nozzle wiper sits on the right of the hopper; mesh: the wiper holes are on the -Y wall |

Heights are given above the nose's foot (model Z 0), depths from model X.

Precision limits:

| Limit | Size | Note |
|---|---|---|
| Flat faces | about 0.003 | design values come back as 1.998, 5.005, 40.998 |
| d3.6 holes | facet step 8.8 deg typical, 26 deg worst; chord error 0.005 typical, 0.05 worst | diameter from a circle fit through the vertices, residual 0.004 |
| d2.0 holes | facet step 12.5 to 20 deg; chord error up to 0.02 | fit residual 0.007 |
| Flange slot ends | 5 to 6 facets per half-round | mesh length 4.95 to 4.99; arcs fit R1.61, giving 5.05. Take 5.0 +/- 0.1 |
| Bin corners | 10 deg facets on R5, chord error 0.02 | |
| Corner radii | none on the exit piece or the trough | every section corner is square in the mesh |

## Part 1: `waste-chute-exit.stl`, the chute itself

**What it is.** One piece in three zones along its depth: an open-topped hopper that stands in the chamber under the purge position, a flange with four slots, and a closed duct that falls 29.5 degrees to a short nose.
The PDF photo shows the hopper in the chamber against the rear wall with the stock nozzle wiper on its right-hand rim (PDF).
That the flange screws to the chamber's rear wall, that the duct crosses a cavity behind that wall, and that the nose enters the back panel's opening are inferred.

| Feature | Value (mm) | How derived | Confidence |
|---|---|---|---|
| Bounding box | 104.25 deep x 64.8 wide x 92.43 tall | mesh bounds | high |
| Volume | 43,533 mm3 | mesh | high |
| Watertight | yes. One solid, plus two zero-volume slivers (8 faces each) under the floor at X 126.2 to 131.0, a CAD leftover | mesh | high |
| Floor slope | 29.50 deg below horizontal, falling to the rear | normal of both floor faces | high |
| Floor thickness | 2.0 | distance between the two floor planes | high |
| Second slope | 29.13 deg on the undersides of the hopper walls and the flange | facet normal | high |
| Overall run of the floor | 100.15 horizontal, 56.7 drop, 115.1 along the slope (hopper's front inside face to the nose's step) | centre-line section | high |

### Hopper (X 93.75 to 147.5, in the chamber)

| Feature | Value (mm) | How derived | Confidence |
|---|---|---|---|
| Outside | 53.75 deep x 45.0 wide (46.2 over the pad) | plan and cross sections | high |
| Entry mouth, inside | 47.8 deep x 39.8 wide, open top | plan section at Z 85.2 | high |
| Walls | 2.6, all four | sections | high |
| Rim height | 92.43 above the nose's foot on the front, rear and right walls | mesh | high |
| Left wall (printer's left) | low: top chamfered from 66.73 inside to 74.43 outside, 18 to 26 below the rim | cross section X 120 | high |
| Depth below the rim | 33.2 at the front wall, 60.2 at the rear wall | floor plane | high |
| Wiper pad | on the right wall: 25.5 long from the front face, 3.8 thick (wall 2.6 plus 1.2 proud), from the rim down to Z 79.1, then a 1.2 x 3.0 chamfer | sections | high |
| Wiper holes | 2 x d3.60 through the pad, axis across the printer; 10.00 apart; 7.6 and 17.6 from the hopper's front face; 7.2 below the rim | circle fit | high |
| Rim notch over the holes | 21.0 long (2.6 to 23.6 from the front face), 3.1 deep, floor 4.1 above the hole centres | section | high |
| Pin holes | d1.99 through the front wall and the rear wall, coaxial, axis front to back; 3.0 inside the left wall's outer face, 3.0 below the rim; 47.8 between the walls | circle fit | high (size), purpose unknown |
| Window through the rear wall | 40.0 wide x 36.0 tall (vertical), top edge at Z 67.43 | cross section X 145.5 | high |
| Throat | 40.0 wide x 35.2 vertical, 30.7 square to the floor, at the rear wall's inside face | floor plane and window edge | high |
| Inside width step | 39.8 becomes 40.0 at X 130.8, then 40.9 at the flange's rear face | plan section Z 63.2 | high |

### Flange (X 147.5 to 150.8)

| Feature | Value (mm) | How derived | Confidence |
|---|---|---|---|
| Size | 64.8 wide x 40.8 tall x 3.3 thick; an ear 9.95 wide each side of the duct | section X 149 | high |
| Height span | Z 26.6 to 67.4 (bottom edge follows the slope) | mesh | high |
| Slots | 4, each 3.2 wide x 5.0 long (+/- 0.1), long axis vertical, through the 3.3 | section, arc fit | high (width), medium (length) |
| Slot spacing | 55.6 across, 23.2 up | slot flats | high |
| Slot centres | Z 40.0 and 63.2; each column 5.35 outside the duct's outer side face | mesh | high |
| Upper slots to duct | 6.3 below the duct's roof top, 4.3 below the passage ceiling | mesh | high |
| Hopper rear wall to flange | the rear wall's back face is 0.75 ahead of the flange's front face; they do not overlap in height, so this is a step, not a slot that grips sheet | mesh | high |
| Panel thickness | not given by this part: no lip or slot grips sheet metal | mesh | high |

### Closed duct and nose (X 150.8 to 198)

| Feature | Value (mm) | How derived | Confidence |
|---|---|---|---|
| Duct outside | 44.9 wide; top at Z 69.5; 42.2 long from the flange's rear face to the shoulder (45.5 from its front face) | sections | high |
| Duct inside | 40.9 wide; walls, roof and floor 2.0 | sections | high |
| Shoulder | at X 193 the roof and upper walls stop: a flat face 44.9 wide from Z 41.0 to 69.5 (28.5 tall), facing the rear | mesh | high |
| Nose | open-topped U, 5.0 long, 44.9 wide x 41.0 tall outside, 40.9 wide inside | section X 195.5 | high |
| Nose foot | the underside reaches Z 0 for the last 1.0; 2.3 higher at the shoulder | centre-line section | high |
| Exit mouth | 40.9 wide x 36.4 tall at the shoulder (floor at Z 4.6), 39.0 tall at the tip | floor plane | high |

### Passage stations

Inside size of the passage along its length. "Square" is the clear height square to the floor (vertical x 0.870).

| Station X | Where | Inside width | Clear height, vertical | Square to floor | Walls |
|---|---|---|---|---|---|
| 100 | hopper, at the wiper | 39.8 | open top; floor 35.2 below the rim | | 2.6, pad 3.8 |
| 120 | hopper | 39.8 | open top; 46.5 below the rim, 20.9 below the low wall | | 2.6 |
| 140 | hopper | 40.0 | open top; 57.9 below the rim | | 2.6 |
| 145.5 | window in the rear wall | 40.0 | 36.0 | 31.3 | 2.6 |
| 152 | duct, behind the flange | 40.9 | 39.7 | 34.6 | 2.0 |
| 170 | duct | 40.9 | 49.9 | 43.4 | 2.0 |
| 190 | duct | 40.9 | 61.2 | 53.3 | 2.0 |
| 193 | shoulder (exit mouth below Z 41.0) | 40.9 | 36.4 | 31.7 | 2.0 |
| 197.3 | nose tip | 40.9 | 39.0, open top | | 2.0 |

## Part 2: `chute.stl`, a trough with six magnet pockets

**What it is.** A straight U channel, closed at one end, with six ears on its open rim, each holding a 5 mm cube magnet flush with the rim face (mesh).
The page says the magnets are "for mounting" (PDF). That the rim face sits against the steel back panel, turning the trough into a closed duct below the exit, is inferred; the page does not say where it goes and the photo does not show it.

| Feature | Value (mm) | How derived | Confidence |
|---|---|---|---|
| Bounding box | 150.0 long x 63.0 wide (over the ears) x 40.0 deep | mesh bounds | high |
| Volume | 42,995 mm3 | mesh | high |
| Watertight | yes, one solid | mesh | high |
| Channel inside | 41.0 wide x 38.0 deep x 148.0 long | sections | high |
| Channel outside | 45.0 wide x 40.0 deep | section | high |
| Walls, floor, end wall | 2.0; square corners | section | high |
| Ends | one closed (2.0 wall, full height), one open | lengthwise section | high |
| Magnet pockets | 6, each 5.005 square x 5.0 deep, open to the rim face: no clearance on a 5 mm cube | facet loops | high |
| Pocket spacing | 54.0 across the channel, 70.5 along it (three per side, 4.5 in from each end) | pocket centres | high |
| Ears | 9 x 9 x 9 blocks outside each wall, flush with the rim, 2.0 around each pocket | mesh | high |
| Holes, slots | none | mesh | high |

The trough's section (41.0 inside, 45.0 outside) is the nose's section (40.9 inside, 44.9 outside): the two are drawn to line up (inferred, medium).

## Part 3: `k2-plus-bin.stl`, a free-standing bin

**What it is.** An open-topped box with one leaning end and a finger grip pressed into each long side (mesh). It has no feature that touches the printer; that it stands behind the printer under the chute is inferred from its name.

| Feature | Value (mm) | How derived | Confidence |
|---|---|---|---|
| Bounding box | 60.0 wide x 149.4 long x 195.0 tall | mesh bounds | high |
| Volume | 163,043 mm3 of plastic | mesh | high |
| Watertight | yes, one solid | mesh | high |
| Foot | 60.0 x 125.0 | section at Z 1 | high |
| Rim, outside / inside | 60.0 x 149.4 / 56.0 x 145.4 | section at Z 194.9 | high |
| Walls and floor | 2.0 | sections | high |
| Leaning end | 7.1 deg out, 24.4 over the height | facet normal | high |
| Vertical corners | R5 outside, R3 inside | corner spans | medium (10 deg facets) |
| Grips | 25.4 wide x 65.4 tall (Z 67.3 to 132.7), 7.0 deep, one each long side, centred 30.0 from the upright end; 42.0 between them inside | facet loops, sections | high |
| Holes, slots, hooks | none | mesh | high |

## What this implies about the printer itself

All of this section is inferred from the replacement. None of it was measured on a printer.

| Feature | Value (mm) | How derived | Confidence |
|---|---|---|---|
| Back-panel opening for the chute | at least 44.9 wide; at least 38.7 tall, and 41.0 if the nose goes in level | the nose is the only part of the right size to enter it | medium |
| Chute passage where it meets the panel | 40.9 wide x 36 to 39 tall | exit mouth | medium (the replacement's own passage; the stock one may differ) |
| Depth from the chute's mounting face to the panel's inside face | 42.2 or 45.5, by which flange face seats | flange to shoulder | low to medium |
| Chute's fall | 29.5 deg; the floor drops 56.7 over 100 of depth | floor | medium (the designer's choice inside a fixed envelope) |
| Purge entry above the panel opening | the hopper's rim is 92.4 above the opening's bottom edge and its front face is 99.3 ahead of the panel's inside face, if the nose's foot rests on that edge | rim, shoulder | low to medium |
| Chute mounting screws inside the machine | four, on a 55.6 x 23.2 rectangle, M3 by the 3.2 slots; upper pair 63.2 above the nose's foot | flange slots | medium (pattern), low (that the stock chute uses the same four) |
| Nozzle-wiper screws on the chute | two, 10.0 apart, in a wall 3.8 thick on the chute's right; d3.6 holes | pad and holes; PDF photo shows the wiper there | medium to high |
| Chute wall thickness | 2.6 where the chute stands in the chamber | hopper walls | low (a replacement need not copy wall thickness) |
| Panel sheet thickness | no reading | | |

### Against what was already believed

| Belief | This model | Verdict |
|---|---|---|
| Panel opening about 46 wide x 42 tall | nose 44.9 x 41.0 outside: 0.55 clear each side, 1.0 in height | agrees. The mesh sets a floor (44.9 x 41.0), not the opening's own size |
| Two M3 cover screws 50.95 to 51 apart, on a line 23.65 above the opening's bottom edge | no feature uses them. The flange's slots are 55.6 x 23.2, four of them, 42 to 46 inside the panel. The trough has no holes; its magnets are 54.0 x 70.5 | not tested. The 23.2 is a row spacing on a different face, not the 23.65 |
| | a 45.0 trough passes between two 5.5 heads 51 apart (45.5 between heads); its 63.0 ears do not | consistent, weakly |
| The owner's chute cover is 44.76 wide inside | nose 44.9 and trough 45.0 outside: 0.14 to 0.24 wider | near agreement. The nose would not slide inside the stock cover; it would butt it or need the cover off |
| Chute walls inside the machine 2.5 to 3.5 | hopper walls 2.6; pad under the wiper 3.8; flange 3.3; duct 2.0 | agrees for "the chute wall to the side of that 2.5" (2.6) and for "a little over 3.5 mm" where the wiper pinches (3.8). Disagrees for the forward wall "~3 to 3.5mm (hard to measure)": 2.6 here |
| Wiper screw slots about 10.05 apart (derived), "~9.5" read direct (`parts.md`) | 10.00 | agrees with 10.05 |

### Left open by the model

- **Which flange face seats.** Rear face on the chamber side of the wall (screws from the chamber) or front face on the cavity side. The photo does not resolve it. It moves the wall-to-panel depth between 42.2 and 45.5.
- **How the duct gets in.** Its tall end (67 x 44.9) passes neither a 46 x 42 panel opening nor a hole the 40.8-tall flange could cover top and bottom. Either the wall opening is taller than the flange and the hopper's rear wall closes it above, or the back panel comes off.
- **How far the nose stands out of the panel.** At most 5.0 less the sheet. If it stands proud at all, the trough cannot lie over it (41.0 inside against 44.9), so the trough would hang below it, closed end down, as a pocket. If the nose ends flush, the trough can cover the opening, closed end up, as a downspout.
- **The d2.0 pin** across the hopper above its low wall: a hinge or a knock-off bar, purpose not stated.
- **The rim notch (21.0)** against the stock wiper's 20.4 inside its wings and 21.7 outside: which face it takes is not settled.
- **Whether the d3.6 holes** take a screw straight through or a heat-set insert: the page does not say.

## Images

Section and outline plots (light on dark):

| File | Shows |
|---|---|
| `exit-profile-xz.png` | Side profile of the exit piece on its centre line: hopper, flange, duct, shoulder and nose, with depths, heights and the 29.5 deg floor |
| `exit-stations-yz.png` | Nine cross-sections along the passage, seen from behind the printer, with inside widths and clear heights |
| `exit-panel-face.png` | The nose, the duct at the shoulder and the flange seen from behind the printer, with the believed 46 x 42 opening and 51 mm screw pair drawn over them in red |
| `exit-plan-xy.png` | Plan sections through the wiper holes (Z 85.2) and through the upper flange slots (Z 63.2) |
| `trough-sections.png` | The magnet trough: plan just under the rim face and a cross-section through a pair of ears |
| `bin-sections.png` | The bin: lengthwise section, section across the grips, plan at mid-height |

Renders (pale part, blue feature edges, dark ground) and the page's photo, not kept in this repo:

| File | Shows |
|---|---|
| `renders/render-waste-chute-exit-iso.png` | Exit piece from the rear right: nose, duct, flange ear, hopper with its two wiper holes |
| `renders/render-waste-chute-exit-iso2.png` | Exit piece from the front left: into the hopper, the low left wall, the flange slots |
| `renders/render-waste-chute-exit-front.png` | Exit piece from the printer's right: the slope, the shoulder step, the pad and its notch |
| `renders/render-waste-chute-exit-right.png` | Exit piece from behind the printer: the nose mouth, the flange and its four slots |
| `renders/render-chute-iso.png` | Trough from above its rim: six magnet pockets, the closed end at the far left |
| `renders/render-chute-top.png` | Trough rim face square on |
| `renders/render-chute-iso3.png` | Trough from below: plain back, ears |
| `renders/render-k2-plus-bin-iso.png` | Bin from above, one grip |
| `renders/render-k2-plus-bin-left.png` | Bin side on: the leaning end and a grip |
| `renders/render-k2-plus-bin-iso2.png` | Bin from the leaning end |
| `pdf/img-000.png` | The page's one photo: the hopper in the chamber under the purge position, wiper on its right rim |

## How it was measured

Scripts beside this file, run with `uv run --project <workshop> python -I <script> <args>`: `survey.py` (bounds, volume, watertight), `facets.py` (flat faces and the loops in them), `sections.py` (section outlines at stations), `holes.py` (circle and arc fits, facet sizes), `plots.py` (the six plots), `render.py` (the renders).
