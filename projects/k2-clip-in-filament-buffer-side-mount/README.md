# K2 Plus clip-in filament buffer side mount

Purpose: the owner's mount that clips onto the side of the K2 Plus vertical filament buffer and carries the spool
holder, screwed through the round tab. Was `k2-spool-holder-mount`.

![the part in print pose](out/k2-clip-in-filament-buffer-side-mount_scad_pv_views.png)

Source: the owner's `k2-plus-vertical-buffer-spool-holder-mount.3mf` (Google Drive, `3d printing/`; Printables
1877354). Its mesh is kept as `ref_mount_body.stl` and `ref_mount_tab.stl`. Since 2026-12-04 `model.scad` redraws it
from that mesh, so the plate can thin and the clips can take root fillets. A test checks the redrawn clips, hooks and
holes against the mesh.

## First print, 2026-12-04, and what changed

Printed flat in ASA with a five-fin comb welded under each hook. The combs were nearly as strong as the clips, and
picking them out snapped clips off flush with the plate, at a layer line (owner's photos). The fins were unioned into the
part, so their 0.5 "necks" fused to the hooks.

| What | Was | Now | Why |
|---|---|---|---|
| Plate | 5.0 thick | 2.5 | owner, 2026-12-04: "only needs to be ~2.5 (but solid)" |
| Clip roots | square | radius 3 fillet on each clip's Y ends, radius 1 on its inner face; radius 1 on the end walls' inner roots | the clips broke at the root |
| Print pose | flat on the plate | turned 45° about Y onto a 2.0 chamfer on the plate's outer bottom edge | every layer crosses a clip at 45°, not along its root; every hook catch face, wall face and the plate underside slopes at 45° and needs no support |
| Supports | four welded fin combs, 2.2 cm³ | two breakaway fins, objects of their own, 2.6 cm³ | they meet the plate 4.3 and 15.9 up, so what is printed so far stands over its supports at every layer |

Plastic: part 23.1 cm³, fins 2.0 and 0.6 cm³.

## Print

- Pose: as modelled. The part's chamfer strip (2.8 × 120) and the fins' feet are the bed contact. Use a full brim on
  all three; ASA curls, and the part is 49 tall.
- Mid-print the centre of mass drifts off the bed strip from about 4 mm up. The low fin catches the plate there, the
  high fin at 16; a test checks every 0.2 mm that it stays over what holds it.
- Each fin is 1.0 thick and 120 long, its top 1.0 below the plate's underside (0.71 square to it), touching only at
  0.5 ribs every 5 mm. Rock them off with pliers.
- Solid plate: set infill to 100 % for the part object in the slicer. The 3MF carries no settings yet; the old saved
  settings did not carry onto a two-object plate.
- `shop build` notes three slivers under a line: the knife edges of the screw holes and the tab's rim at the top of the
  45° pose. They print as a ragged edge; deburr the holes.

| Overhang | Rung |
|---|---|
| Hook catch faces, clip inner faces, plate underside | 2: turned to 45° |
| Tipping: centre of mass past the bed strip, mid-print | 3: two breakaway fins |

## Fits

| Pair | Fit | Note |
|---|---|---|
| Clips over the buffer | snap, the owner's: inner faces 35 apart, catch 25 above the plate top, 4.5 reach | unchanged; the plate's top is the datum, so thinning moved the bottom, not the catch |
| Inner root fillet, radius 1, against the buffer's edge | pencil | if the buffer's corner is sharp, it rides up to 1 mm on the fillet and the catch may not engage: scrape the fillet, or set `fillet_in = 0` |
| Screw holes | 4.3, the owner's | unmeasured screw |
