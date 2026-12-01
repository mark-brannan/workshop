# K2 nozzle wiper

Purpose: wipe the K2 Plus nozzle across a short sprung PTFE tube over the chute, then through a brass brush past the chute's lip.
This variant drops the silicone. A variant that keeps the silicone beside the brush is not designed yet.

![the part in print pose](out/k2-nozzle-wiper_scad_pv_views.png)

Along the wipe, as the stock wiper is laid out (owner): the chute, the tube where the metal blade was, the lip with its two
screws, the brush where the silicone was.

One ASA piece. A slot sits over the lip and two screws clamp it. On the chute side the tube lies along the lip in a clip
on the end of a leaf spring, so what the nozzle sheds falls in the chute: the nozzle glances over the tube's round top and the
spring takes up the height. The spring is one leaf, 0.9 thick and 25 wide, with a single 6 radius bend. Past the lip the
brush head stands upright in an open trough against the back jaw, pinched by one M3 screw; it lifts out from above, and
with it out the mount screws are reachable.

Mount and tube position are pencil, from a published part for the K2,
[Printables 1739044](https://www.printables.com/model/1739044-k2-standard-filament-wiper-mod) (Paul Dryden, CC BY-NC 4.0;
`ref_k2_filament_wiper.stl`), with the slot widened. This print is the first fit test (owner's call): no gauge.

## Fits, and what a millimetre of error does

| Pair | Fit | Number | If it is off |
|---|---|---|---|
| Slot over the lip | slip, loose; the screws close it | 4.0, pencil (published 3.0 was too narrow) | too wide: nothing. Too narrow: a reprint |
| Mount screws | through 3.6, self-tapped 2.8 | 10 apart, 6.2 below the lip's top, pencil | no slack in the tapped holes: a reprint |
| Tube in its clip | light snap; one M2 pins the bore | 4.0 tube, pencil | loose: the M2 holds it. Tight: open `clip_open` |
| Tube height | sprung against the nozzle | axis 0.3 below the lip's top, 11 out, pencil | the spring takes a millimetre either way |
| Spring's give | about 6 N per mm pressed down, 1 along the wipe, at 2 GPa (PETG, ASA); 0.6 % strain per mm down (curved-beam estimate, not a test) | leaf 0.9 thick, pencil | too stiff or too soft: `spring_t`, the leaf's width, `spring_r`; a reprint |
| Brush head in its trough | slip, pinched | trough 11.0 for a 10.5 head (owner) | the pinch screw takes it up |
| Bristle tips | 0.7 above the tube's top | head 7.4 + bristles 14 (owner, both ~) | low: shim under the head. High: trim the bristles |
| Room past the lip | "there is depth" (owner) | trough floor 19 below the lip's top, 17 back from it | less than that: a reprint with a shallower trough and cut bristles |

The brush head is cut to 25 or less along its 40 length, the easy direction (owner).

## Still to do on the printer, after the part fits

The wipe has to reach from the tube to the brush, about 25 across the lip. Which `box.cfg` line that is, and which end
moves, is unread: the two wipe lines are listed below.

## The fit test (owner, 2026-11-30)

- "I printed it and it broke. I'm not sure if this was a problem with the material (I used ASA-CF) or the nozzle size (unsure) or something with slicer settings (possibly wrong layer heights?)". The job is not in the printer's history. Where it broke: not said.
- On the mount: "I think it was a little off, but the width of the slot that goes over the plastic edge/lip was too narrow, if I remember correctly".
- "the loopy bends (springs) leading to the ptfe tube mount point were weak and we had breakage".
- "in the original design the tube is a very short section that runs perpendicular to the direction of the wipe itself"; "the spring accounts for variation in tube height naturally: the head just gently glanced over the rounded surface of the tube".
- Brushes on hand: "bristles are ~8mm wide by 32mm long, and the head of the brush where the bristles mount is ~40mm long and 10.5mm wide, 7.4mm tall/thick. The bristles extend from the surface of the plastic brush head ~14mm." The head's 40 length is the easy one to cut; height and width are harder.
- The stock wiper from above, along the wipe: "[    0    ][ 1 ][2][ 3 ] where 1 is the thin piece of metal that we are replacing with ptfe tube, 2 is the lip of the chute where the screws go through, 3 is the silicone brush area. And 0 is the open space for the chute."
- On the model of 2026-11-30 (brush beyond the tube): it puts the brush over the chute, "increasing risk of blockage", or the tube outside it; and on its spring: "It was weak before and now is thinner and has potentially less give (unclear)".
- How the brush sits at 3: "Upright, there is depth"; and "I want to also consider a variant of the design that keeps BOTH the brass brush and the silicon piece, vs a variant that drops the silicone piece entirely in favor of the brass brush".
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

- Plain ASA; the fit test prints in it (owner, 2026-11-30). The part lives in a 50 °C chamber, and ASA-CF makes the leaf about twice as stiff and snaps near 2 % strain (typical figures, no datasheet read).
- Sliced as Generic ASA, 0.20 Strength, High Temp Plate, bed 90, nozzle 260, chamber 50: 7.25 g, 38 min, on the printer as `k2-nozzle-wiper_ASA_38m.gcode`.
- Stands on its end: every wall is an extrusion along the print's Z, and the spring bends within its layers, not across them.
- Overhangs: none flat. The screw holes are point-up; the far rest closes over the slot as a 45° roof.
- Hardware: two mount screws (M3 self-tapping, length unproven), one M2 x 8 self-tapping for the tube, one M3 for the brush.
- 7.1 cm3.

## Files

- `out/k2-nozzle-wiper_scad.3mf`: one object, `nozzle-wiper`.
