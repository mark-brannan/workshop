# K2 Plus clip-in filament buffer side mount

Purpose: the owner's mount that clips onto the side of the K2 Plus vertical filament buffer and carries the spool
holder, screwed through the round tab. Was `k2-spool-holder-mount`.

![the part in print pose](out/k2-clip-in-filament-buffer-side-mount_scad_pv_views.png)

Source: the owner's `k2-plus-vertical-buffer-spool-holder-mount.3mf` (Google Drive, `3d printing/`; Printables
1877354). Its mesh is kept as `ref_mount_body.stl` and `ref_mount_tab.stl`. Since 2026-12-04 `model.scad` redraws it
from that mesh, so the plate can thin and the clips can take root fillets. A test checks the redrawn clips, hooks and
holes against the mesh.

## Holes behind the buffer (`part-under.scad`, drawn 2026-12-08, not printed; sliced alone 2026-12-11)

For the rear feed ([`../k2-plus-rear-feed/`](../k2-plus-rear-feed/README.md)): the buffer hangs upright left of the exhaust
shell, its outlet pointing nearly straight up at the Y. The side tab is dropped. Eight countersunk holes sit behind the
buffer in a 30 grid, two columns of four (owner, 2026-12-08: "holes all the way around (8 total)", even spacing). Any two
neighbours fit the printer's two bracket screws, 30 apart: three heights upright, either way up, or the buffer level.
Screw the plate on first, then clip the buffer in over the heads.

- The plate is 4 thick here, not 2.5, so a 90° countersink 9 across leaves 1.5 of land under an M4 flat head. The clips
  keep their reach, measured from the plate top. Plastic grows by about 1.5 × the plate's area.
- It needs flat-head screws in place of the bracket's own. Their thread and length are unmeasured (pencil).
- A side tab with three holes was drawn too; it put the plate 4–5 from the exhaust shell. Countersunk only (owner, 2026-12-08).

| Overhang | Rung |
|---|---|
| Countersink cones in the 45° pose | 1: small round holes, print bare |
| Upper hooks' tips (the left clips', print pose) | 3: a hook fin under each, as in Print |

Sliced alone on `plates/buffer-mount-under-asa.plate`: ASA, 0.20 Strength, outer brim 5, 100 % infill, High Temp
Plate (settings borrowed from the 2026-12-04 print's project). 31.65 g, 1 h 42 (Orca's estimate, 2026-12-11).
`plates/out/buffer-mount-under-asa.gcode` has no layer island: every layer's extrusion meets the layer below.

![holes behind the buffer](out/k2-clip-in-filament-buffer-side-mount_under_pv_views.png)

## First print, 2026-12-04, and what changed

Printed flat in ASA with a five-fin comb welded under each hook. The combs were nearly as strong as the clips, and
picking them out snapped clips off flush with the plate, at a layer line (owner's photos). The fins were unioned into the
part, so their 0.5 "necks" fused to the hooks.

| What | Was | Now | Why |
|---|---|---|---|
| Plate | 5.0 thick | 2.5 | owner, 2026-12-04: "only needs to be ~2.5 (but solid)" |
| Clip roots | square | radius 3 fillet on each clip's Y ends, radius 1 on its inner face; radius 1 on the end walls' inner roots | the clips broke at the root |
| Print pose | flat on the plate | turned 45° about Y onto a 2.0 chamfer on the plate's outer bottom edge | every layer crosses a clip at 45°, not along its root; the wall faces, the plate underside and the lower hooks' catch faces slope at 45° and need no support. The upper hooks' catch faces slope at 45° too, but their tips are their lowest points and start in mid-air: two hook fins hold them (2026-12-11) |
| Supports | four welded fin combs, 2.2 cm³ | two breakaway fins, objects of their own, 2.6 cm³ | they meet the plate 4.3 and 15.9 up, so what is printed so far stands over its supports at every layer |

Plastic: part 23.1 cm³ (26.4 with the holes behind the buffer), fins 2.0 and 0.6 cm³, hook fins 0.6 cm³ each.

## Print

- Pose: as modelled, on purpose (owner, 2026-12-11): "It should (intentionally) be printed on a 45 degree for strength.
  This is a known best practice, it just needs the correct supports, fins, and brim."
- The part's chamfer strip (2.8 × 120) and the fins' feet are the bed contact. Use a full brim on
  all three; ASA curls, and the part is 49 tall.
- Mid-print the centre of mass drifts off the bed strip from about 4 mm up. The low fin catches the plate there, the
  high fin at 16; a test checks every 0.2 mm that it stays over what holds it.
- Each fin is 1.0 thick and 120 long, its top 1.0 below the plate's underside (0.71 square to it), touching only at
  0.5 ribs every 5 mm. Rock them off with pliers.
- Hook fins (`hook-fin-front`, `hook-fin-back`): turned 45°, the upper (left) clips' hook tips are their lowest points,
  about 43 up and 6 off the arm, so they began in mid-air. A fin 1.0 thick, 10 long and about 37 tall stands under
  each tip on the plate's top face: its foot (6 across, its underside 1.0 above the plate top) touches the plate only
  at 0.5 × 0.5 posts, and its top (1.0 under the tip, widened to 1.7 at 45°) touches the catch face only at ribs
  0.5 along Y and 1.5 across, every 2 mm, starting 0.2 behind the tip. The ribs are wide so a rib layer is still a
  line wide where the tip first grows one; at 0.5 the slicer left an empty layer between them. Snap them off sideways;
  scrape the rib marks off the catch face and the plate top (the buffer bears on both). Orca refuses an object that
  does not start on the bed, so in the 3MF each rides in the part's object as a mesh of its own (`shop.plate`).
- Solid plate: infill 100 %. `plates/out/buffer-mount-under-asa.3mf` carries it, with the outer brim on the part and
  both bed fins; the project's own 3MFs carry no settings.
- `shop build` notes three slivers under a line: the knife edges of the screw holes and the tab's rim at the top of the
  45° pose. They print as a ragged edge; deburr the holes.

| Overhang | Rung |
|---|---|
| Hook catch faces, clip inner faces, plate underside | 2: turned to 45° |
| Tipping: centre of mass past the bed strip, mid-print | 3: two breakaway fins |
| Upper hooks' tips, the lowest points of their catch faces | 3: a hook fin under each, on the plate top |

## Fits

| Pair | Fit | Note |
|---|---|---|
| Clips over the buffer | snap, the owner's: inner faces 35 apart, catch 25 above the plate top, 4.5 reach | unchanged; the plate's top is the datum, so thinning moved the bottom, not the catch |
| Inner root fillet, radius 1, against the buffer's edge | pencil | if the buffer's corner is sharp, it rides up to 1 mm on the fillet and the catch may not engage: scrape the fillet, or set `fillet_in = 0` |
| Screw holes | 4.3, the owner's | unmeasured screw |
