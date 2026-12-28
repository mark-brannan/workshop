# K2 Plus nozzle camera mount, remixed for a fixed-focus endoscope

Purpose: watch the nozzle with the owner's 5.4 mm USB endoscope, which is sharp only at 3–5 cm, by adapting
the published mount so the head sits in a bore on the author's aim and slides to set focus.

Base: "K2 Plus nozzle camera mount",
[Printables 1268383](https://www.printables.com/model/1268383-k2-plus-nozzle-camera-mount), by its Printables
author, licensed CC BY-NC-SA. This remix and the meshes here are shared under the same licence, non-commercial.
`ref_nocarto_v2.stl` is the author's no-Cartographer V2 and `ref_carto_combo_v2.stl` his Cartographer Combo V2,
each as published but for zero-volume debris shells dropped (49 and 21 of them; the solid itself was already
closed). Nothing else of the author's mount is changed.

## What was added (no-Cartographer V2)

A closed tube, 40 long, on the author's cradle axis, from the board plate's front face back through the plate:
bore 5.8, wall 1.6, OD 9.0. At its back end two side slits 8 long and a groove for one cable tie: a tie in the
groove squeezes the bore onto the head or collar, so it does not creep. The tie lies square to the cable's run
and bends round the tube's round OD. The head goes in from the back, lens first (the USB plug will not pass the bore).

![side view](out/k2-nozzle-cam-mount_side.png)

| Distance from the nozzle, along the axis (pencil) | Lens position | View |
|---|---|---|
| 15–30 | forward of the tube, in the author's open cradle; 20+ of head still in the bore | clear |
| 30 | flush with the tube's front | clear |
| 30–50 | drawn back into the bore | narrowing: about ±12 at the nozzle with the lens at 40, ±7 at 50 |

The board plate sits at 30 from the nozzle on this axis, so a lens farther back than 30 looks through the bore.
The nozzle is on the axis, so it stays in view; the edges of the picture go.

## Read from the mesh, 2026-12-04 (agent, pencil)

| Feature | Value |
|---|---|
| Cradle axis | x -0.04; through (y 13, z 8.41); rises 0.0775 per mm going back: it looks about 4.4° down at the nozzle. Circles fitted to the cone at y 12.5–16 (residual 0.01) |
| Cradle | radius 9.0 at y 8 tapering to 7.5 at y 16, open underneath, flared at the mouth (y ≈ 6) |
| Board plate | y 21.6–24.4, x ±12.4, z 4.7–71.7; closed behind the cradle (the bore now passes it) |
| Behind the plate | nothing of the mount (mesh ends at y 24.4), so the tube meets nothing of it there |
| Nozzle | **estimate**: x 0, y -8.5, z 6.7 (on the axis). The arms that clamp the toolhead's nose leave a 30-wide pocket from y +1 back to y -18; the nozzle is taken at its middle. ±8 along the axis |

## Measurements (pen)

| Part | Value | Source |
|---|---|---|
| Endoscope head | 5.4 dia, ~35 long, collar behind it the same diameter, threaded tip | owner, calipers, 2026-12-04 |
| Focus | "Sharp at 3–5 cm" | owner, 2026-12-04 |

## Fits

| Pair | Fit | Clearance | A millimetre of error does |
|---|---|---|---|
| Head in bore | slip, loose | 0.4 on the diameter (pencil) | the gauge settles it before the mount prints; a bore 0.2 tight needs a drill; 0.2 loose the tie takes up |
| Nozzle estimate | — | ±8 along the axis | nothing to the part: the head slides 15–50+ to find focus |
| Axis height at the nozzle | — | unproven | a millimetre puts the nozzle a millimetre off centre in the picture |

Gauge: `part-gauge.scad`, three rings of the tube's own section, bores 5.6, 5.8 and 6.0, 8 tall. The rings stand
upright; the tube's print pose is not chosen yet (Print poses, below), and a bore printed lying down or leaned comes
out less round, so the rings get turned to match the mount once its pose is chosen.

## Before and after a Cartographer: base and camera module (`part-base-module.scad`)

The author's Cartographer Combo V2 with its camera post cut away, and a seat in that corner for a separate camera
module: a flange and the same 40 mm tube (bore 5.8, wall 1.6), held by two M3 screws into heat-set inserts. The
toolhead interface, the clamp screws and their ways in are the author's, unchanged (the test fires rays down each).

![assembled](out/k2-nozzle-cam-mount_base-module_assembled.png)

| Item | Value |
|---|---|
| Sight line | from the nozzle estimate to the centre of the Combo's camera socket: 67.6° from vertical, az 145° in his frame (pencil) |
| Mating face | 34 from the nozzle; the bore runs on into the seat to 30, then a view cone (±8°) opens ahead of it |
| Lens range | 30 (bore end in the base) to 50+, drawn back into the tube; the head slides to focus |
| Screws | M3 × 8, through 3.5 clearance in the 3 mm flange (pencil) |
| Inserts | M3 heat-set, hole 4.0 × 5 deep, as halmet-enclosure-mount (pencil); walls ≥ 1.0 round each |
| Print poses | the base as the author's mesh stands; the module flange-down, tube upright, so the bore prints round |

| Pair | Fit | Clearance | A millimetre of error does |
|---|---|---|---|
| Head in bore | slip, loose | 0.4 (pencil) | as above: the ring gauge settles it |
| Flange on seat | slip, flat face to face; the screws clamp it | base kept 0.3 off the flange's edge and tube | nothing: a flat seat, two screws |
| Screw in flange | clearance | 3.5 for M3 (pencil) | 0.5 tight: drill 3.5 |
| Insert in base | interference by design | hole 4.0 (pencil) | tight: more heat; loose: the insert spins, reprint the base |
| Nozzle estimate | — | ±8 along the line, a few mm across it | across the line, the nozzle sits off centre; the author's aim, about az −24° by report, is −35° here |

Gauge `part-gauge-seat.scad`: the flange with 8 mm of tube, and a 7 mm slice of the seat with both insert holes.
Set the inserts, screw the flange on, slide the head in. The bore rings in `part-gauge.scad` still apply.

Print notes from `shop build` (print stage not opened, nothing added):

- A flat overhang at z 12.1, 5.2 across, near (−13.6, −10.6): the underside of the filled camera socket.
- The module stands 40 tall on a 17 × 20 flange: it gets a brim at the print stage.
- No wall added under two lines (0.9): the seat meets the cut post and front block at 2.1 or more. Thinner: hole edges, and the Combo's own.

The no-Cartographer mount above stays as it was; a combined tube on the Combo (option c) was not built.

## Print poses of the no-Cartographer mount (2026-12-27; none chosen)

Four ways to stand the same mesh on the bed, at one scale. Orange is OrcaSlicer's own tree support, there to show how
much each pose needs holding up; the print would get modelled breakaway fins instead. The base and module above
already have their poses.

![four print poses](out/k2-nozzle-cam-mount_poses.png)

| | Pose | Support | Total, time | Longest flat overhang | On the bed | Tube / plate against the layers |
|---|---|---|---|---|---|---|
| A | as used | 3.6 g | 20.7 g, 1h 37m | 19 mm | 62 mm² | 4° / 90°: the plate is weakest |
| B | on its side | 5.7 g | 22.7 g, 1h 34m | 19 mm | 342 mm² | 0° / 0°: strongest both ways |
| C | tube upright | 9.7 g | 26.5 g, 2h 13m | 47 mm, under the plate | 86 mm² | 86° / 0°: the tube is weakest, its bore roundest |
| **D** | **leaned 45°** | **2.8 g** | **19.9 g, 1h 33m** | **none** | **3 mm²** | **49° / 45°: middling both ways** |

Angles: at 0° a part's length lies in the layers; at 90° it runs across them, and a bend pulls layers apart.
Sliced with the `asa` profile plus tree supports; no pose has been printed.

An agent's pick, not a decision: **D**. It needs the least support, has no flat overhang, and leaves neither the tube
nor the plate at its weakest. The catch: it touches the bed only at its arm tips, so it cannot print without supports.
Its fins and their full brim carry the part, and they have to be drawn first. B is the fallback if a leaned part feels
too risky: the widest foot and the strongest layers, for twice the support.

A sweep of 6,000 directions found one kind of pose with less steep overhang than D: standing on a corner. It took more
support when sliced (5.8 g).

## Open risks

- **The toolhead is not modelled.** The tube was checked only against the mount itself.
- **Y travel.** The tube reaches 37 behind the board plate (to y 61.6), and the head and cable go farther. If
  the plate faces the door, as the author's warning about spacers and door glass suggests, this costs Y travel or
  the glass.
- **Print pose.** Not chosen: Print poses, above, compares four. A pose on the plate's back face, if the author printed
  it so, no longer works with the tube standing out of it; `shop build`'s overhang and tipping notes are for the use pose.
- `shop build` reports thin necks of 0.07–0.24: all in the author's mesh, none on the tube.

## Soft edges, offered (none added)

- A 1.5 fillet where the tube meets the plate's back face: the tube is a cantilever from a 2.8 plate.
- A 0.5 round on the bore's front edge, where the cable bends if the head is pulled back.

## Files

- `out/k2-nozzle-cam-mount_scad.3mf`: one object, `nozzle-cam-mount-nocarto`. 18.24 cm³ (the author's 17.00).
- `out/k2-nozzle-cam-mount_gauge.3mf`: `gauge-bore-5p6`, `gauge-bore-5p8`, `gauge-bore-6p0`. 0.89 cm³.
- `out/k2-nozzle-cam-mount_side.png`: the side view above, from `side_view.py` (run after `shop build`).
- `out/k2-nozzle-cam-mount_poses.png`: the four print poses, from `pose_views.py` (run after `shop build`; needs OrcaSlicer).
- `out/k2-nozzle-cam-mount_base-module.3mf`: `nozzle-cam-module` 1.87 cm³, `nozzle-cam-base` 12.17 cm³ (the Combo 13.44).
- `out/k2-nozzle-cam-mount_gauge-seat.3mf`: `gauge-seat-module`, `gauge-seat-base`. 2.20 cm³.
- `out/k2-nozzle-cam-mount_base-module_assembled.png`: the module on the base, from `assembly.py` (run by `shop build`).
