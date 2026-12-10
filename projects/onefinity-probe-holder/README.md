# Onefinity touch-probe holder

Purpose: park the Onefinity touch probe on a vertical surface in front of you (bench or enclosure side), cords still
attached, angled so you can reach in and lift it out. The probe drops in point first, as a diamond, either face toward
you. Its two lower edges sit in a 90° V, and its top leans out toward you 20°, so gravity holds it against the
support on your side: a square the size of the pocket, point down in the V, 0.5 mm inside the pocket's upper edges,
its top corner rounded R2 for the hand: the pocket's inside corner is a round relief, so the corner has room.

- **Flat face toward you:** the flat face rests on the square; the machined face points up, toward the wall, open between the fins.
- **Pocket face toward you:** the probe slides straight down over the square (the pocket is open on its two lower
  edges), the square ends up in the pocket, and the lip's two legs hang past its upper edges, so it can't slide
  sideways. The V carries the probe, never the lip's step.

The V sides reach 43 mm up, about half the probe; the square reaches 72 mm, past the probe's centre of mass (46 up).
The top stays open. The cords leave the two upper edges and nothing gets in their way. The V is a true 90° for its first 28 mm,
then opens out 5 mm a side over its last 15: a wide mouth, so a probe tossed in finds its seat by sliding. The V's side walls carry on level toward the wall as fins until
they meet the 5 mm plate, so they hold the cradle up; their outsides are flat faces with rounded tops. Fins meet the
plate through an R6 concave fillet. The point is open: one horizontal cut, the bed, 12 mm above the tip at the support
and at the tip on the wall side; the fins and plate end on the same line, so the tip hangs free. Outside edges are
rounded, the V arms' top edges R2; the square's rim is rounded on both faces. The fins' outer edges along the V stay
square, since their lower side faces down in print.

![probe in place](out/assembly.png)

![centre-line sections, each face toward you](out/assembly_sections.png)

## Files (out/)

`onefinity-probe-holder_scad.3mf` / `.stl`: the holder at a 20° lean, 60 mm deep from the wall, printed as installed: the plate's lower edge on the bed. `onefinity-probe-holder_lean-15.3mf` / `.stl`: the same holder at 15°, 54 mm deep (`part-lean-15.scad`, which sets `tilt` and nothing else). The lean is the `tilt` slider in OpenSCAD's Customizer, 10° to 30°; a test holds both ends. `assembly.png`, `assembly_sections.png`: the probe seated in it each face toward you, lip orange, pocket blue, and centre-line sections; `assembly.py` redraws them on every `shop build`.

Hardware: 2 × #8 (4 mm) countersunk wood screws, about 25 mm long, through a 5 mm plate. Both sit at the plate's top (z 45), just above the cradle (the fins top out at 34.3), where the probe's weight pulls the plate off the wall; the plate ends 11 mm above them. A driver reaches them straight on, its countersink just clear of the fins; the square's edge stands 7.6 mm from each screw's axis, 45 mm out from the plate, so a bit holder up to 10 mm across passes it and a drill's chuck needs a bit longer than that.

## Measured, and from what

| Value | mm | Source |
|---|---|---|
| Probe block | 63.5 × 63.5 × 18.8 | owner, caliper |
| Pocket | 54 × 54, square to the block, in one corner, open on two edges; leaves 15 thick | owner, caliper; photos |
| Lip | 9.5 wide along the two upper edges (63.5 − 54) | derived |
| Pocket's inside corner | a round relief, wider than the lip; diameter unmeasured | photo, 2026-12-10 |
| Cord exits | roughly centred on the two lipped edges | owner |

## Guessed

| Value | Now | Why |
|---|---|---|
| `tilt` | 20° from vertical, top out toward the user | owner: 15 to 20, top out, bottom near the wall. Printed at 30°, 69.9 mm deep; owner, 2026-12-10: "decrease the overall depth of the part so it doesn't stick out from the wall as much". 20° is 60.3 mm deep, 15° 54.3; a millimetre of lean either way changes nothing but the depth. Owner, 2026-12-10: "Can we make it adjustable and release both versions when we publish it?" |
| `fit_t`, `fit_v` | 1.0, 0.8 a side, plus a 5 mm flare over the V's last 15 mm | loose drop-in that guides itself. Owner, 2026-12-10, on the wide mouth: "easier to quickly reseat the probe, even if done haphazardly or sortof 'tossing it' back in the cradle when working quickly". The first print's flare ran from 12 mm up, so its V opened to 97° and the probe rocked in it (owner, 2026-12-10: "it feels like maybe the cradle is not a perfect 90 degrees"); unproven in print as redrawn. No gauge: the full print is the first test of the fits (owner, 2026-12-10: "skip the gauge") |
| `v_depth` | 43 | owner: cover about half the probe, top open |
| `open_v` | 12 | owner: about 10 mm of the point open, a flat cut |
| `sq_gap`, `sq_r` | 0.5, 2 | owner: a square support that fits the pocket, either face down. Printed at 1.5 and R4; owner, 2026-12-10: "a little bit undersized...it works", "a little play, a few mm at least". 0.5 so the V still seats first; if the square prints 0.5 fat a side the probe rests on the square's edges instead, which holds it as well: an edge to sand at worst |
| Screws | 2 at ±25, z 45, just above the cradle; holes 5, countersink 10 | #8 wood screws, loose; printed holes run small. High, because the load pulls the top of the plate off the wall |

## How overhangs are held (print orientation = as installed)

- The flattest underside on the part, the fins' run level to the plate, leans 43° from horizontal (measured on the mesh; 41° at the first print's 30° lean: owner accepts).
- The open point's cut is the bed: the cradle, fins and plate all start on it.
- The square's lower edges run on the V's outer lines; its outer face leans out at 70°.
- The R6 fillet where the fins meet the plate runs from vertical at the plate to the face it joins, so it is never flatter than that face.
- Screw holes run horizontally with teardrop tops. Countersinks are 90° cones.
- No flat overhang left: the test allows under 1 mm².

Volume 68.2 cm³, 60.3 mm deep from the wall (62.9 cm³ and 54.3 mm at 15°). Not sliced as redrawn. The first print (30° lean, 75.1 cm³, 69.9 mm deep; fit report in [prints/log.md](prints/log.md)) was sliced in ASA with the K2 Plus ASA settings borrowed from the buffer side mount (0.20 Strength, brim ears 5, High Temp Plate): 57.0 g, 2h11 (2026-12-10).
