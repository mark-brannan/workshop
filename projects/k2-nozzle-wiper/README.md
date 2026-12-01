# K2 nozzle wiper

Purpose: wipe the K2 Plus nozzle on a PTFE tube, then on a strip of brass brush. No silicone, no metal plate, no spring.

![the part in print pose](out/k2-nozzle-wiper_scad_pv_views.png)

One rigid PETG body. A slot sits over the printer's lip and two screws clamp it. The tube snaps into a clip and one M2 screw
pins its bore. The brush strip, cut from a plastic-handled brush, stands in an open trough beside the tube and is pinched
by one M3 screw, so it lifts out from above with the part still mounted.

Every number is pencil. The mount and the tube's place come from a published part for the K2,
[Printables 1739044](https://www.printables.com/model/1739044-k2-standard-filament-wiper-mod) (Paul Dryden, CC BY-NC 4.0;
`ref_k2_filament_wiper.stl`), with the slot widened. This print is the first fit test (owner's call): no gauge.

## Fits, and what a millimetre of error does

| Pair | Fit | Pencil | If it is off |
|---|---|---|---|
| Slot over the lip | slip, loose; the screws close it | 4.0 (published 3.0 was too narrow) | too wide: nothing. Too narrow: a reprint |
| Mount screws | through 3.6, self-tapped 2.8 | 10 apart, 6.2 below the lip's top | no slack in the tapped holes: a reprint |
| Tube in its clip | snap, 0.24 squeeze at the mouth | 4.0 tube | loose: the M2 still pins it. Tight: open `clip_open` |
| Tube height | meets the nozzle | axis 0.3 below the lip's top, 11 out | low: no wipe. High: the nozzle drags. One parameter, a reprint |
| Brush in its trough | loose, pinched | 10 wide, 12 long, 10 deep | small: trim the handle. Large: the screw takes it up |

Unread: which way the wipe runs. The design takes it along the lip, tube first, brush to the right.

## Still to do on the printer, after the part fits

Lengthen the wipe to reach the brush: `clean_pos_right_x` in `box.cfg`, 170 to about 182.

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

- PETG. Stands on its end, the tail down: every wall is an extrusion along the print's Z.
- Overhangs: none flat. The screw holes are point-up; the far rest closes over the slot as a 45° roof.
- Hardware: two mount screws (M3 self-tapping, length unproven), one M2 x 8 self-tapping for the tube, one M3 for the brush.
- 9.8 cm3.

## Files

- `out/k2-nozzle-wiper_scad.3mf`: one object, `nozzle-wiper`.
