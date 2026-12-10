# K2 Plus rear exhaust shell (B1)

One shell over both rear ports and the purge chute, with a slide door at the chute's foot.
What was asked, the owner's words and every measurement: [`../k2-plus-mods/rear-exhaust.md`](../k2-plus-mods/rear-exhaust.md).
Not ready to print: this is the shape drawn to scale for the owner to look at.

![assembly](out/assembly.png)
![foot section](out/foot-section.png)
![overlay on 1503481](out/overlay-1503481.png)

## Fixed by the owner

- **The cutout does not move.** "The position of the cutout, relative to the holes and the overall pill shape
  must be invariant" between 1503481 and ours (owner, 2026-12-07): the pill covers the panel's fans and vent holes.
  Pinned by `test_cutout_stays_where_1503481_has_it`.

  | Feature | Ours | 1503481 mesh (agent, re-read 2026-12-09) |
  |---|---|---|
  | Pill width, bottom | 311.2, y -50.6 | the same |
  | Port centres | (+-105, 0) | the same |
  | Chute screws | 3.6 at (15, 67.1), (66, 67.1) | the same |
  | Chute cover's top | y 87.8 at its lip on the panel, a wall over the hole's top edge; the roof falls to y 73.4 at the flat face | y 86.6 overall |
  | Chute opening | x 17.5 to 63.5 (46), inside top y 85.4: on the hole's edges, [dimensions](../k2-plus-mods/dimensions/README.md) (pencil) | x 17.5 to 63.5, y 43 to 85 |

  So the chute is 0.62 narrower each side than the mesh's opening and stops 0.8 short of its top.
  All of it is the mesh's word, not a measurement of the printer.
- **The two outlet brackets are identical and interchangeable** (owner, 2026-12-09).
  Pinned by `test_outlet_brackets_are_interchangeable`.

## Open

- **Coverage against 1503481 (agent, 2026-12-09, both from meshes):** projected on the panel, ours with the brackets
  covers everything 1503481 covers (the pill, the fans, both chute screws within 0.03), except, then, the chute cover's two
  top corners (R6, about 0.3 mm short). The cover's lip now stands on the hole's edges, R3 outside (owner, 2026-12-09:
  "match the shape and size of the actual chute opening"); the picture predates it. ![compare](out/compare-1503481.png)
- **Fan opening size: unknown** (owner, 2026-12-09: "I don't know yet ... it probably doesn't matter that much").
  The 90 circle is the mesh's guess.
- **Gravity vents: drawn 2026-12-10, all pencil, nothing printed.** Under Drawn. Open on them:
  - The open lid stands about 6 above the outlet's mouth (measured off the section picture). Whether the riser has that much straight bore above the outlet is unknown.
  - Open at its stop the lid leaves about 59% of the outlet's area (computed).
  - The weight screws: M3 x 4 self-tappers at 0.5 g each is a guess; none weighed.
  - What is still undecided about the system (the outside fan's switch, the purge):
    [`../k2-plus-mods/rear-exhaust.md`](../k2-plus-mods/rear-exhaust.md), Gravity vents.

## Fit, as printed

- Test cutout piece (round-boss, 29-deep iteration, printed by 2026-12-09): "good. The fit is a little loose but
  acceptable" (owner). It speaks for that iteration only.
- Vent lid on its saddles (printed 2026-12-10, tried on the bench; owner, 2026-12-10): "it's very easy to drop into
  place but I think just a little too easy to fly up and out of place." "I can easily 'blow' up through the bottom
  and knock the lid out of place through breath from a short distance. Even a very gentle but focused blow through
  pursed lips can flip it up, back and then slipping down into the space between the saddle and the back wall so it
  is 'locked' upright." Otherwise: "seems like it will be functional". The hinge is being redrawn.

## Drawn

The one design: the thin cutaway shell, 29 deep, friction joint with a thin lip, angled (ramped) outlet brackets
printed mouth down (owner, 2026-12-09). Older designs (56 deep with outlets inside and port posts, proud hoods,
flat brackets, lap and lip joints) are gone from the model, the view and this page; git history before 2026-12-09 holds them.

- Shell 311.2 x 101.2 (pill) x 29, flat face on the bed, open side up; the printer's back panel closes it.
- Chute between two full-depth ribs, 46 apart: the hole's width. Above the pill the cover is a 4 mm lip square to the
  panel, then a roof 30° off vertical and sides 15° in, down to the flat face (owner, 2026-12-09: "30° roof"; the
  side lean is pencil). Each raised top's outer end follows 1503481's round end up to the window, then goes straight up: the wall's inside on the window's outer edge (34.4 out from the port centre, 2.4 past the bracket), one wall with the lip's side and the gusset down to where the round end turns out (y about 37, an R6 fillet there); its top corner R1.2, leaving a flat beside the window.
- Below the chute hole each rib is open but for one fin, 1.3 thick, leaning 45 degrees into the chute over the recess.
- Recess: a 76 mouth in the pill's floor, shoulders sloping about 49 degrees to a 42 throat 20 below, radius 5 at each turn.
- Door: 2 x 45.4 plate through the flat face, 2 into each side wall; its lip stops it against the face. Below it, 12 of U-section.
- Magnets: four 6 mm, one each side of each outlet, inside the shell at the panel face (owner, 2026-12-09). Each bracket screw's pad runs on to the panel as a foot, the pocket in its middle, so a magnet pulls on the block its screw bites. Two more, for the door's pull, inside on the pill's floor each side of the basin's mouth, x -5 and 86, each on a 45 degree corbel up the floor wall (owner, 2026-12-09). A seventh the same way under the top wall at x 0, the shell's middle (owner, 2026-12-09).

  ![magnet feet, panel side](out/magnet-feet.png)
- Outlets: the outline raised flat to the pill's top over each port. Under each outlet a window in the back, 30 down
  from its upper edge; the bracket is 1503481's outlet (63 x 48 outside, 1.85 wall, mouth at y 80) on a box with no
  floor over the window. The box's walls pass through the back's 2.4, line on line, inside a 1.2 x 3 lip round the
  window; two M3 flat or pan head self-tappers down the mouth hold it (about M3 x 12: pencil, agent), acetone weld if wanted. Air in: about 2,750 mm² against the outlet's 2,630.
- Gravity vent, one in each outlet (pencil; owner, 2026-12-09: the balanced lid with a counterweight, "C"; turned round
  2026-12-10: "flipping them around so the long end sits against the screw pads to rest", "simple and flat for the bracket
  portion", "a small break away support"). A flat lid, 1 thick, level when shut, its underside 4.4 above the bracket's foot, 0.4 over an M3 pan head on its seat (owner, 2026-12-10: "drop the vent down a little").
  No axle: a knife under the lid, 2 tall, lies in a V saddle on each side wall, 9 in from the front wall (the one away
  from the panel). The long side, 34.9, runs back to the panel-side wall; its chamfered edge lies on a 45° seat round
  the panel-side and side walls (put back, owner, 2026-12-10), and it rests on the two screw gussets' flat tops;
  a lip on the front wall covers the tail's end. Under the 8.1 tail a bar, 40 x 6 x 5, with six blind pilots for M3 x 4
  self-tappers: each screw driven in is a weight. Each pilot stops 1.5 short of the lid's top face, so no air passes the lid. Fans on, the long side lifts off the blocks and the tail drops until
  the lid lands on the saddles' low shoulder at 65°, leaning toward the front. It goes in last, lowered down the mouth at
  its open angle; nothing holds it but the walls, and it lifts out the same way to reach the bracket's screws.
  The seat crosses the screws' bores; the bores are cut through it, open from the mouth.

  ![vent in section](out/vent-section.png)

  | Opens at (computed from the mesh, ASA 1.07; nothing measured) | Pa |
  |---|---|
  | bare lid, 3.7 g | 8.8 |
  | each screw in the bar (0.5 g, pencil) | about 0.7 less |
  | all six | 4.6 |

  A lower figure is a longer or taller bar (`vent_bar`), or heavier steel in it.

  | Pair | Fit | Clearance (pencil) | A millimetre out |
  |---|---|---|---|
  | lid in the outlet, across and at the panel side | slip, loose | 0.4 each side and at the panel-side wall, top edge to wall | tight: sand the lid's edge; slack: it still lies on the 2 wide seat, and leaks a little |
| lid's long end on the screw gussets | rests, flat on flat | none: the gussets' tops are the lid's underside, shut | one high tilts the lid off the seat; sand it |
  | lid's tail to the front wall | slip, loose | 0.9, so the tail's top corner clears the wall as it swings (0.36 at the nearest) | tight: the lid binds part way open; sand the tail |
  | knife in its saddles | loose | the knife's edge on the V's floor when shut, the long end on the seat and the gussets | the lid tilts and opens a gap at the blocks: a reprint of the lid, 3.7 g |

  The test plate's bracket now carries the seat, screw gussets, saddles and lip, so the test plate and one lid
  (`out/k2-rear-exhaust_vent-lid.3mf` holds two) are the cheap first print of all three fits.
  As the bracket prints, mouth down, every new face is 45° or upright but each saddle's shelf, 2 x 3.4, and each screw
  gusset's flat top, 25 up from the bed: two lobes, each 2.5 out from a wall, the bore between, printed bare (rung 1).
- Screw corners: each screw 3.15 from the outlet's side and panel-side wall. With the vent, the bracket's corner gusset is
  14.9 along each wall at the face and cut flat 4.4 up, where the lid rests (8.7 legs; owner, 2026-12-10: "like gussets in
  the corners"). Without it (`vent = false`), as drawn first: on the bracket, a corbel 12.8 along each wall
  at the face on the shell, falling 45° into the corner, no flat floor tab; the head sits on a flat seat, 1.6 of
  solid over a 3.6 clearance hole, in a 6.0 bore from the mouth (owner, 2026-12-10: no countersink; flat or pan head
  self-tappers; the seat's small overhang as it prints does not matter; the corbel's 45° holds it up as it prints and
  adds strength after). The corbel is sized from the bore and the seat so its 45° face meets the bore's rim at the
  seat: the head bears on its whole ring and nothing starts mid-air. About 0.16 cm³ more than the countersink, both
  screws. Whether the head seats flat and the bracket does not rock: the test plate, by hand.
- Where the bracket bears on the shell: an R4 fillet where the raised top meets the back, and a 1.2 gusset each side
  of the box in line with the lip: a right triangle along the raised top's whole inside, 26.6 from the back to the panel, 45° down to the back (owner, 2026-12-09).
  Each shell screw pad is a plain prism tied to its gusset: from the side a 45/45 V 9 deep, its ridge on the pilot's axis,
  its panel-side corner cut square 1.6 in front of the pilot so the pilot is walled all round: printed panel side up, the bed-side 45° is its only overhang, from 3.2 inside the pilot out to the gusset's outer face (owner, 2026-12-09). Screw bite 11.4, full round to the ridge. The top's corner triangle grows with the pad so the pad ends under solid top.
- Brackets print mouth on the bed, the box's bottom-front corner ramped at 48° (`ramp`), a 0.6 chamfer round the
  mouth (`mouth_ch`); no flat roof: "it need not be printed with a horizontal overhang at all" (owner, 2026-12-08).

![screw bosses, panel side](out/screw-bosses.png)
![bracket screw section, before and now](out/bracket-screw-section.png)
![brackets as they print](out/bracket-print-pose.png)
![test plate as it prints: the shell piece round the left window, and the left bracket mouth down](out/test-plate.png)

### Test print (`part-test-plate.scad`): what it must be

Owner, 2026-12-10. AGENTS.md, Derived prints, is the general rule; this is its instance.

- The test print is the left outlet's bracket, whole, and the shell cut away round that outlet's window. Both are the
  main model's own: `bracket(-1)` turned mouth down, and `shell()` cut by a box. The bracket SHALL NOT differ from the
  bracket in the main assembly.
- Its 3D view is `out/k2-rear-exhaust_outlets_3d.html`. That page shows the test print only (as it fits, lifted off,
  vent open, as it prints), every body drawn from `part-test-plate.scad`.
- `shop build projects/k2-rear-exhaust` regenerates the test print's 3MF, that view, and each plate in `plates/` that
  lists it. Nothing else is run by hand.
- `test_test_print_is_the_main_model` fails when the bracket or the shell piece in the plate that prints is not the
  main model's, or when `part-test-plate.scad` sets anything but `part`.
- The shell piece's one breakaway fin, under the rim strip, is a separate body, 0.6 clear of the top's corner
  triangles at each end.

### Gauge: the friction joint, thin lip (`part-gauge.scad`, ASA)

Three pieces, cut from the parts that print, in their print poses:

| Piece | What it is | Volume (model) |
|---|---|---|
| `gauge-window` | the back round the left window, 10 kept beyond its lip, with the 1.2 x 3 lip; back on the bed, as the shell prints | 4.6 cm³ |
| `gauge-box` | the box's three walls at size, through the back and lip and 6 on; a 3 x 4 strap ties the open top as the outlet does; outer end on the bed, the inserting end up | 3.3 cm³ |
| `gauge-box-plus0.1` | the same, 0.1 over each side and the bottom, marked by a flat tab on its right; for sanding down | 3.5 cm³ |

Sliced with the last ASA job's settings (Generic ASA, 0.20 Strength, High Temp Plate, no brim): 11.59 g, 47 min.
The window's edges meet the bed as the shell's do, so the gauge reads the first-layer squish the shell will have.
Test (`test_gauge_...`): the at-size box seats line on line, 0.5 off it rubs; the +0.1 box overlaps by design, a small sandable amount.

What it answers: the at-size box slides in, is snug, or binds; whether the +0.1 box sands down to a close fit; whether the lip stops the walls square.

## Pencil

Every position is from 1503481's mesh, unchecked on the printer; a millimetre off at the ears or ports is a reprint.

| Dimension | Value | Source | A wrong guess costs |
|---|---|---|---|
| Throat | 42 | the printer's chute opening is 46 x 42 (mesh); a purge piece is "no more than 15mm diameter on the high end (and probably less than 10mm on average)" (owner's estimate, 2026-11-30) | a jam above the door; a reprint to widen |
| Recess | 76 mouth, 20 deep | agent | too shallow or narrow: pieces rest on the floor; too deep: the foot meets what is below |
| Door clearance | 0.3 a face and edge | agent | a door to sand, or a loose one that leaks |
| Magnets | 6 x 3, four at the outlets' screw pads , two inside on the pill's floor and one under the top wall's middle (6 mm: owner, 2026-12-07; 3 thick: agent) | pencil | a thicker magnet stands proud of the rim and holds the rim off the panel: deepen `mag_h` |
| Panel under each magnet | solid steel: the top four's edges 3.8 outside the port's 90 circle, the right floor one's 0.3 | mesh | a magnet over the grille's perforations holds little: move it out along the pad |
| Chute side | right of centre seen from behind | mesh | a reprint: the shell mates one way round |
| Right port's edge | x 60 if the opening is the mesh's 90 circle | mesh | the right rib stands 2.9 to 5.3 inside it, and the port leaks into the chute: the chute jogs left, as 1503481's cover does |

## Fits

| Pair | Fit | Clearance |
|---|---|---|
| Door in its slot | slip, loose | 0.3 a face, 0.3 an edge (pencil) |
| Shell on the panel | the rim is the one clamp surface; magnets sit 0 to 0.2 under it | unproven |
| Cutaway box in its window, thin lip | friction: line on line, finished by sanding or acetone; or +0.1 a side sanded down (interference by design) | 0; unproven, the gauge |

Gauge before any full print: the foot alone (ribs, recess, slot, stub) with the door.

## Overhangs

None on the bed: every wall, rib, groove, notch and pocket stands upright; the door prints waste side down.

**Chute screws.** One wall each side of the chute, no outer wall (owner, 2026-12-10: the double wall "looks like
overengineering"; the pad accessible from outside "like a simple wing", no deep counterbore). Each wall curls into the
chute round its screw, leaving a 6.4 round channel (head 5.5 plus 0.45 each side) from the flat face down to a 3 thick
wing at the panel face, so a short M3 (about M3 x 8, pencil, agent) goes straight in with nothing over the head. The
curl narrows the chute to about 42.2 for some 10 mm at each screw, the throat's width at the door. The head sits flat
(owner: "I want you to flatten it", no countersink): as printed the seat is a 6.4 bridge between two 45° webs, the curl
its third side, about 32 mm² a wing, 0.6 more past each web. Head 5.5 is pencil: Creality's wiper guide gives M3 with
an H2.0 key, so an ISO 4762 socket cap (parts.md); a bigger head widens the channel about 1 mm per mm.

## Not drawn yet

- The seal between rim and panel, the lids, the face's edge (square now), and what hangs below the door.
