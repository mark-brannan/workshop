# K2 nozzle wiper

Purpose: a fit test of a published PTFE-tube nozzle wiper on the K2 Plus.

The model is a published one, unchanged: Paul Dryden's "K2 (STANDARD) Filament Wiper Mod",
[Printables 1739044](https://www.printables.com/model/1739044-k2-standard-filament-wiper-mod), CC BY-NC 4.0.
`ref_k2_filament_wiper.stl` is its STL; `model.scad` only stands it on the bed.

## Unproven

- The listing says K2, not K2 Plus. Nothing has been measured on this printer's wiper mount. The print is the fit test.
- Tube only, no brush. Nothing in the mesh matches the stock pad numbers in [small-mods.md](../k2-plus-mods/small-mods.md).
- Which way up it mounts is the agent's reading of the listing's photos: tube on top, mount screws level.
- The author printed PETG, 100% infill. 0 recorded makes on 2026-11-29.

## The fit test (owner, 2026-11-30)

- "I printed it and it broke. I'm not sure if this was a problem with the material (I used ASA-CF) or the nozzle size (unsure) or something with slicer settings (possibly wrong layer heights?)". The job is not in the printer's history. Where it broke: not said.
- On the mount: "I think it was a little off, but the width of the slot that goes over the plastic edge/lip was too narrow, if I remember correctly".
- Next is a design of our own: a PTFE tube with a brass brush, the silicone optional. Widening the wipe move in `box.cfg` is allowed. All numbers pencil; the full part is the first fit test, no gauge and no caliper ask (owner's call).

## Read from the printer (2026-11-30)

- The toolhead's height is fixed; the bed moves. A wiper on the frame meets the nozzle at one height, set by the part alone.
- `box.cfg` holds two wipe lines: X135 to X160 at Y378 (`clean_left_pos`, `clean_right_pos`, beside the purge point X133 Y378) and X160 to X170 at Y374 (`clean_pos_left_x`, `clean_pos_right_x`, `clean_pos_middle_y`). Which one runs over the wiper is unread: the move is in compiled code.

## Numbers read from the published mesh (2026-11-29), not from this printer

| Feature | mm |
|---|---|
| Overall | 20.0 along the tube, 21.4 x 28.2 across |
| Shells | mount and spring, overlapping 0.2; one piece once sliced |
| Mount screws | two, 10.0 apart: a 3.25 hole countersunk to 6.5, a 3.0 gap, a 2.8 hole 3.9 deep |
| Mount slot | 3.0 high, 7.8 deep |
| Mount pocket | 17.4 x 11.6 x 1.3 deep |
| Tube bay | 16.0 long; a 2.05 hole and a 5.0 x 1.0 head recess at each end |
| Tube axis to the wall behind it | 1.6: a 4.0 tube presses in 0.4 |
| Tube axis to the pocket's centre | 15.7 |
| Spring legs | 1.45 thick; the two inner ones 3.0 wide, at each end only |

## Print

- Hardware, from the listing: one M2 x 20 self-tapping screw, or two M2 x 8. Mount screws: not listed.
- Pose: the listing gives none. Here it lies on its side, the spring's outline on the bed.
- Overhangs are the author's shape, as published; none holds itself up. `shop build` warns of three flat ones, 3.0 to 4.5.
- It does not warn of the worst: at z 17 the two inner spring legs start in the air, 1.45 wide and about 17 long.

## Files

- `out/k2-nozzle-wiper_scad.3mf`: two objects, `wiper-spring` and `wiper-mount`.
