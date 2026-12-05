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
upright; the tube's print pose is not chosen yet, and a bore printed lying down comes out less round.

## Cartographer Combo V2: not built

Its seat does not match. Sections and renders of `ref_carto_combo_v2.stl` find no horizontal half-round cradle:
its board holder is an upright half-round post (x -19..-12) with a rectangular socket 7 × 11.5 under it, open
downward, turned about 24° about Z; the 6.0 bores slanting 46° are clamp-screw holes square to the V faces, as on
the no-Cartographer arms. The author's aim for the combo could not be read from the mesh, so a tube "on the same
axis" has no axis yet. What would settle it: the author's photo of the combo fitted, or the owner's word on
where its camera looks.

## Open risks

- **The toolhead is not modelled.** The tube was checked only against the mount itself.
- **Y travel.** The tube reaches 37 behind the board plate (to y 61.6), and the head and cable go farther. If
  the plate faces the door, as the author's warning about spacers and door glass suggests, this costs Y travel or
  the glass.
- **Print pose.** Model first: no pose chosen. A pose on the plate's back face, if the author printed it so, no
  longer works with the tube standing out of it; `shop build`'s overhang and tipping notes are for the use pose.
- `shop build` reports thin necks of 0.07–0.24: all in the author's mesh, none on the tube.

## Soft edges, offered (none added)

- A 1.5 fillet where the tube meets the plate's back face: the tube is a cantilever from a 2.8 plate.
- A 0.5 round on the bore's front edge, where the cable bends if the head is pulled back.

## Files

- `out/k2-nozzle-cam-mount_scad.3mf`: one object, `nozzle-cam-mount-nocarto`. 18.24 cm³ (the author's 17.00).
- `out/k2-nozzle-cam-mount_gauge.3mf`: `gauge-bore-5p6`, `gauge-bore-5p8`, `gauge-bore-6p0`. 0.89 cm³.
- `out/k2-nozzle-cam-mount_side.png`: the side view above, from `side_view.py` (run after `shop build`).
