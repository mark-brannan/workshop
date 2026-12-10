# Onefinity touch-probe holder

Purpose: park the Onefinity touch probe on a vertical surface in front of you (bench or enclosure side), cords still
attached, angled so you can reach in and lift it out. The probe drops in point first, as a diamond, either face toward
you. Its two lower edges sit in a 90° V, and its top leans out toward you 30°, so gravity holds it against the
support on your side: a square the size of the pocket, point down in the V, 1.5 mm inside the pocket's upper edges,
its top corner rounded R4 for the pocket's milled inside corner.

- **Flat face toward you:** the flat face rests on the square; the machined face points up, toward the wall, open between the fins.
- **Pocket face toward you:** the probe slides straight down over the square (the pocket is open on its two lower
  edges), the square ends up in the pocket, and the lip's two legs hang past its upper edges, so it can't slide
  sideways. The V carries the probe, never the lip's step.

The V sides reach 43 mm up, about half the probe; the square reaches 72 mm, past the probe's centre of mass (46 up).
The top stays open. The cords leave the two upper edges and nothing gets in their way. The V flares out 4 mm a side
toward its top so the probe finds its seat by sliding. The V's side walls carry on level toward the wall as fins until
they meet the 5 mm plate, so they hold the cradle up; their outsides are flat faces with rounded tops. Fins meet the
plate through an R6 concave fillet. The point is open: one horizontal cut, the bed, 12 mm above the tip at the support
and at the tip on the wall side; the fins and plate end on the same line, so the tip hangs free. Outside edges are
rounded, the V arms' top edges R2; the square's rim is rounded on both faces. The fins' outer edges along the V stay
square, since their lower side faces down in print.

![probe in place](out/assembly.png)

![centre-line sections, each face toward you](out/assembly_sections.png)

## Files (out/)

`onefinity-probe-holder_scad.3mf` / `.stl`: the holder, printed as installed: the plate's lower edge on the bed. `assembly.png`, `assembly_sections.png`: the probe seated in it each face toward you, lip orange, pocket blue, and centre-line sections; `assembly.py` redraws them on every `shop build`.

Hardware: 2 × #8 (4 mm) countersunk wood screws, about 25 mm long, through a 5 mm plate. Both sit at the plate's top (z 45), just above the cradle (the fins top out at 39.9), where the probe's weight pulls the plate off the wall; the plate ends 11 mm above them. A drill or driver reaches them straight on, its countersink just clear of the fins.

## Measured, and from what

| Value | mm | Source |
|---|---|---|
| Probe block | 63.5 × 63.5 × 18.8 | owner, caliper |
| Pocket | 54 × 54, square to the block, in one corner, open on two edges; leaves 15 thick | owner, caliper; photos |
| Lip | 9.5 wide along the two upper edges (63.5 − 54) | derived |
| Cord exits | roughly centred on the two lipped edges | owner |

## Guessed

| Value | Now | Why |
|---|---|---|
| `tilt` | 30° from vertical, top out toward the user | owner: 15 to 20, top out, bottom near the wall |
| `fit_t`, `fit_v` | 1.0, 0.8 a side, plus a 4 mm flare at the V's top | loose drop-in that guides itself. No gauge: the full print is the first test of the fits (owner, 2026-12-10: "skip the gauge") |
| `v_depth` | 43 | owner: cover about half the probe, top open |
| `open_v` | 12 | owner: about 10 mm of the point open, a flat cut |
| `sq_gap`, `sq_r` | 1.5, 4 | owner: a square support that fits the pocket, either face down. Gap so the V seats first; R4 for the pocket's inside corner, its radius unmeasured |
| Screws | 2 at ±25, z 45, just above the cradle; holes 5, countersink 10 | #8 wood screws, loose; printed holes run small. High, because the load pulls the top of the plate off the wall |

## How overhangs are held (print orientation = as installed)

- V arm undersides: 52° from horizontal. The fins' undersides, run level to the plate, lean 41°: owner accepts.
- The open point's cut is the bed: the cradle, fins and plate all start on it.
- The square's lower edges run on the V's outer lines; its outer face leans out at 60°.
- The R6 fillet where the fins meet the plate runs from vertical at the plate to the face it joins, so it is never flatter than that face.
- Screw holes run horizontally with teardrop tops. Countersinks are 90° cones.
- No flat overhang left: the test allows under 1 mm².

Volume 75.1 cm³, down from 87.0 with the quarter-circle support and the ledges. Sliced in ASA with the K2 Plus ASA settings borrowed from the buffer side mount (0.20 Strength, brim ears 5, High Temp Plate): 57.0 g, 2h11 (2026-12-10).
