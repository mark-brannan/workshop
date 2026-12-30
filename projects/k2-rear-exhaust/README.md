# K2 Plus rear exhaust shell (B1)

One shell over both rear ports and the purge chute, with a slide door at the chute's foot.
What was asked, the owner's words and every measurement: [`../k2-plus-mods/rear-exhaust.md`](../k2-plus-mods/rear-exhaust.md).
Printed in ASA, as [print-status](../../print-status.md) has it:

- the shell alone, 2026-12-17: the owner saw poor bonding on the layer after the first resume; not yet looked at off the plate;
- the segment adapter, a second bracket, a vent lid and the chute's door on one plate, 2026-12-18: not yet looked at by the owner.

The test prints before them, and the shell's, are in the [print log](prints/log.md).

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
- Fan opening: covered by the printer's pictures and diagrams, [dimensions](../k2-plus-mods/dimensions/README.md) (owner, 2026-12-16).
- **Gravity vents: the cone hinge, drawn 2026-12-10 in pencil, first printed 2026-12-11 (one lid, on the test plate).** Under Drawn. Open on them:
  - Open at its stop the lid leaves about 47% of the outlet's area, panel side of the lid (from the mesh, in plan). The knife lid left about 59%: the pivot went from 9 to 15 in from the front wall so the bar clears the box's ramped floor.
  - Open at its stop the lid's top edge is 0.4 under the outlet's mouth (from the mesh); nothing stands above the mouth.
  - Screws in the bar make the lid easier to open and harder to hold wide open: six take 11.3 Pa at 65° (table under Drawn). What the fans give there is unknown.
  - The weight screws: M3 x 4 self-tappers at 0.5 g each, head 5.6 x 2.4, is a guess; none weighed.
  - The shut lid's rest: each gusset's top shows about 2 mm² beside the 3 wide seat, which lies 0.05 under the lid's edge. The print decides which bears.
  - Tried by the owner on the 2026-12-11 test print: "seemed to have a decent fit" (2026-12-16).
  - What is still undecided about the system (the outside fan's switch, the purge):
    [`../k2-plus-mods/rear-exhaust.md`](../k2-plus-mods/rear-exhaust.md), Gravity vents.

## Fit, as printed

- Test cutout piece (round-boss, 29-deep iteration, printed by 2026-12-09): "good. The fit is a little loose but
  acceptable" (owner). It speaks for that iteration only.
- Vent lid on its saddles (printed 2026-12-10, tried on the bench; owner, 2026-12-10): "it's very easy to drop into
  place but I think just a little too easy to fly up and out of place." "I can easily 'blow' up through the bottom
  and knock the lid out of place through breath from a short distance. Even a very gentle but focused blow through
  pursed lips can flip it up, back and then slipping down into the space between the saddle and the back wall so it
  is 'locked' upright." Otherwise: "seems like it will be functional". The hinge is redrawn for it: the cone hinge,
  under Drawn, first printed 2026-12-11.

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
- Segment adapter (`part-adapter.scad`; pencil, printed 2026-12-18, not yet looked at by the owner): what hangs below the door, for the purge chute's printed
  segments. The shell is not changed. Owner, 2026-12-17: "the bend is necessary"; the ball "still 'out' and down, not
  straight down"; "the inner wall of that section is parallel to the panel and the outer wall is transitioning out".
  - Sleeve: 2 thick on three sides of the stub, cut back round the door's pull. The stub's end rests on a ledge that
    catches 1.7 of its wall on three sides.
  - Walls: 2 through the duct, thinning down the neck to the ball's 0.8, the segments' own (measured on the mesh,
    2026-12-17: median 2.0; the first draw ran 5 to 7.7 at the sides and under 1 at the panel).
  - Duct: its panel-side wall stays on the panel for 25; its outer wall leans out 60° off vertical.
  - Neck and ball: 8 of round neck, then the segments' ball, 60 across, on one line 30° off vertical, out from the panel.
    The ball's centre is 43 from the panel.
  - Bond (agent's pick, not tried): an M3 x 6 self-tapper through each side of the sleeve into the stub's 4.4 wall, its
    2.5 pilot drilled through the sleeve's hole; an acetone weld, ASA to ASA, if the screws work loose.
  - Prints ball rim on the bed, its line upright: 17.6 cm³ of model, 84 tall.

  ![segment adapter](out/adapter.png)
- Outlets: the outline raised flat to the pill's top over each port. Under each outlet a window in the back, 30 down
  from its upper edge; the bracket is 1503481's outlet (63 x 48 outside, 1.85 wall, mouth at y 80) on a box with no
  floor over the window. The box's walls pass through the back's 2.4, line on line, inside a 1.2 x 3 lip round the
  window; two M3 flat or pan head self-tappers down the mouth hold it (about M3 x 12: pencil, agent), acetone weld if wanted. Air in: about 2,750 mm² against the outlet's 2,630.
- Gravity vent, one in each outlet (pencil; printed, see the top of this page; owner, 2026-12-09: the balanced lid with a counterweight, "C"; turned round
  2026-12-10: "flipping them around so the long end sits against the screw pads to rest", "simple and flat for the bracket
  portion", "a small break away support"). Its hinge is the cone hinge (owner, 2026-12-10: "let's move forward with the
  new hinge concept. I do still want the larger lips on all sides where it is practicable to have lips, and I do still
  want to try and support 65 degree opening."; shown the reworked study: "Yes, model it"). It replaces the knife in its V
  saddles, which a breath blew out (Fit, as printed).
  A flat lid, 1 thick, level when shut, its underside 4.4 above the bracket's foot, 0.4 over an M3 pan head on its seat (owner, 2026-12-10: "drop the vent down a little").
  - Hinge: under each end of the lid a cone point, tip out at the side wall, on an axis 15 in from the front wall (the
    one away from the panel) and 3.5 under the lid. Each lies in a groove in a boss on its side wall: a V floor under
    it, a roof 0.3 over it, a closed end toward the front wall. The roofs keep the lid down; the cones centre it side to side.
  - Long side: the outlet's full width, back to the panel-side wall, 28.9 from the axis. Its underside rests on the two
    screw gussets' flat tops; its chamfered edge lies over a 45° seat, 3 wide, on the panel-side wall and on each side
    wall behind its boss (put back, owner, 2026-12-10).
  - Tail: 10 from the axis, narrow between the bosses, under lips: 7 out from the front wall, 4.8 out from each side
    wall as far as 4.5 short of the axis.
  - Weight: under the tail a bar, 40 x 6 x 12, with six blind pilots up into its foot for M3 x 4 self-tappers: each
    screw driven in is a weight. Each pilot ends 8.5 short of the lid's top face, so no air passes the lid. The foot hangs
    8.5 below the axis, so the weight pulls the lid toward shut from every angle up to its stop, bare or with all six screws.
    Against the hinge's friction at its worst (0.9, pencil; calculated), only two, three or four screws let it fall shut
    from every angle. Bare it can stick open past about 50°, with six within about 10° of shut. Three has the most to spare.
  - Stop: fans on, the long side lifts and the tail drops until the lid's top lands on a strip up each side wall, at 65°.
  - In and out: it goes in last, after the bracket's screws, tilted 60 to 75°, tail down. Each cone goes down a way in,
    open to the mouth, 5 panel-side of its home; the lid is laid back and slid 5 toward the front wall, over a 0.4 ridge.
    It comes out the same way, to reach the bracket's screws.
  - The seat crosses the screws' bores; the bores are cut through it, open from the mouth.

  ![vent in section](out/vent-section.png)

  The pressure across the lid that its weight balances, at each angle: computed from the lid's mesh, the pressure taken
  as even over the lid (ASA 1.07; each screw 0.5 g at the bar's foot, pencil; nothing measured).

  | Open, degrees | Bare lid, 5.4 g: Pa | Six screws in the bar: Pa |
  |---|---|---|
  | 0, to open it | 7.3 | 4.6 |
  | 5 | 7.1 | 5.4 |
  | 10 | 6.9 | 6.3 |
  | 15 | 6.7 | 7.1 |
  | 20 | 6.4 | 7.8 |
  | 25 | 6.1 | 8.5 |
  | 30 | 5.7 | 9.1 |
  | 35 | 5.3 | 9.7 |
  | 40 | 4.8 | 10.1 |
  | 45 | 4.3 | 10.5 |
  | 50 | 3.8 | 10.8 |
  | 55 | 3.2 | 11.1 |
  | 60 | 2.6 | 11.2 |
  | 65, at its stop | 2.0 | 11.3 |

  Each screw takes about 0.45 Pa off what opens the lid and adds about 1.5 Pa to what holds it at 65°. Bare, the lid
  would go over centre at 81°, 16° past its stop.

  Shut, the lid has one rest: the screw gussets' flat tops under its long end. Every other face keeps a gap: the seat
  0.05, the lips 0.2, each boss's top 0.3, each cone's roof 0.3. Each cone lies on its groove's floor.

  | Pair | Fit | Clearance (pencil) | A millimetre out |
  |---|---|---|---|
  | long side in the outlet, across and at the panel side | slip, loose | 0.4 each side and at the panel-side wall, top edge to wall | tight: sand the lid's edge; slack: it still lies over the 3 wide seat, and leaks a little |
  | long end on the screw gussets | rests, flat on flat | none: the gussets' tops are the lid's underside, shut | one high tilts the lid; sand it |
  | chamfered edge over the seat | clear; flagged: 0.05 can land touching | 0.05 | high: the lid rests on the seat, not the gussets, and still shuts; low: it leaks more |
  | cone in its groove | loose | 0.05 under it as drawn, where it bears; 0.3 over it to the roof | tight: the lid binds, sand the cone; slack: the lid lifts further before the roof stops it |
  | narrow part between the bosses | slip, loose | 0.4 each side; the cones' slopes centre it first | tight: sand the lid's sides |
  | tail under its lips | clear | 0.2 over the lid's top | a lip low: the lid cannot lie level; sand the lip's underside |
  | tail's end to the front wall | clear | 5 | nothing |
  | cone over the ridge, going home | interference, by design | the ridge 0.4 high, the lift under the roof 0.3 | too stiff: sand the ridge; none: an open lid can creep toward its way out |
  | open lid's top on the stop strips | rests | none at 65° | a strip thick: it stops short of 65°; sand it |
  | bar, its screws' heads and the open tail over the box's ramped floor | clear | 2.7, 1.2 and 1.1, square to the ramp (computed) | less: a head or the tail's end touches the ramp before 65°; trim the tail's end |

  The test plate's bracket carries the gussets, seat, bosses, lips and strips, so the test plate and one lid
  (`out/k2-rear-exhaust_vent-lid.3mf` holds two) are the cheap first print of every fit above.
  As the bracket prints, mouth down, the vent's faces are 45° or steeper but two kinds, flat over air and printed
  bare (rung 1):
  - each boss's top, 2.4 out from its side wall and 13.9 along it, 25.3 up from the bed: it mates with nothing;
  - each screw gusset's flat top, 25.0 up: two lobes, the bore between, about 2 mm² in all beside the seat.

  The lids print top face down, cones and bar up, nothing overhead.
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
| Magnets (tested, owner, 2026-12-16) | 6 x 3, four at the outlets' screw pads , two inside on the pill's floor and one under the top wall's middle (6 mm: owner, 2026-12-07; 3 thick: agent) | pencil | a thicker magnet stands proud of the rim and holds the rim off the panel: deepen `mag_h` |
| Panel under each magnet | solid steel: the top four's edges 3.8 outside the port's 90 circle, the right floor one's 0.3 | mesh | a magnet over the grille's perforations holds little: move it out along the pad |
| Chute side | right of centre seen from behind | mesh | a reprint: the shell mates one way round |
| Socket over the adapter's ball | 66 across its outside | agent's guess, read off no part | over 86 it touches the panel; the adapter reprints with a bigger `ad_out` |
| Adapter's ball | 60 across, 0.8 wall | `catcherforRing.3mf`, as [printer-chute-transition](../printer-chute-transition/) read it | a socket that will not go on: the adapter reprints |
| Adapter's neck | 8 | agent | a tilted socket's rim meets the duct sooner: the chain swings less |
| Right port's edge | x 60 if the opening is the mesh's 90 circle | mesh | the right rib stands 2.9 to 5.3 inside it, and the port leaks into the chute: the chute jogs left, as 1503481's cover does |

## Fits

| Pair | Fit | Clearance |
|---|---|---|
| Door in its slot | slip, loose | 0.3 a face, 0.3 an edge (pencil) |
| Shell on the panel | the rim is the one clamp surface; magnets sit 0 to 0.2 under it | unproven |
| Adapter's sleeve on the stub | slip, loose; two M3 cross screws or a weld hold it | 0.3 a face (pencil); unproven. No gauge: "I don't think we need to do a gauge" (owner, 2026-12-17), so the adapter's own print is the first test of this fit |
| Stub's end on the adapter's ledge | the one rest along the chute; the sleeve's top stops at the door's slot | 0 |
| Door's pull in the sleeve's cut | clear | 0.6 each side and under it |
| Cutaway box in its window, thin lip | friction: line on line, finished by sanding or acetone; or +0.1 a side sanded down (interference by design) | 0; unproven, the gauge |

The bracket-to-shell fit was tried on the test plate's shell piece (owner, 2026-12-16); `part-gauge.scad` is not printed and not needed before the full print.

## Overhangs

None on the bed: every wall, rib, groove, notch and pocket stands upright; the door prints waste side down.

**Segment adapter.** Rim on the bed, 32.6 mm² of it is flatter than 45° (from the mesh), in two places, both printed
bare (rung 1): the two screw holes' tops, 11.3 mm², small round holes; and a 0.13 mm step round the inside of the waist,
21.3 mm², under a third of a line. Its foot is the ball's 0.8 rim, so it takes the slicer's full outer brim, 5 mm.
Sliced with the shell's settings (Generic ASA, 0.20 Strength, High Temp Plate) (owner, 2026-12-18: "Slice it"):
18.15 g, 1h04, 420 layers; no bridge listed, no slicer warning. Printed 2026-12-18 with the bracket, lid and door.

**Chute screws.** One wall each side of the chute, no outer wall (owner, 2026-12-10: the double wall "looks like
overengineering"; the pad accessible from outside "like a simple wing", no deep counterbore). Each wall curls into the
chute round its screw, leaving a 6.4 round channel (head 5.5 plus 0.45 each side) from the flat face down to a 3 thick
wing at the panel face, so a short M3 (about M3 x 8, pencil, agent) goes straight in with nothing over the head. The
curl narrows the chute to about 42.2 for some 10 mm at each screw, the throat's width at the door. The head sits flat
(owner: "I want you to flatten it", no countersink): as printed the seat is a 6.4 bridge between two 45° webs, the curl
its third side, about 32 mm² a wing, 0.6 more past each web. Head 5.5 is pencil: Creality's wiper guide gives M3 with
an H2.0 key, so an ISO 4762 socket cap (parts.md); a bigger head widens the channel about 1 mm per mm.

## Not drawn yet

- The seal between rim and panel, the lids, the face's edge (square now).
