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
  | Chute cover's top | y 86.6 | y 86.6 overall |
  | Chute opening | x 18.12 to 62.88 (44.76, the cover on the printer today), inside top y 84.2 | x 17.5 to 63.5, y 43 to 85 |

  So the chute is 0.62 narrower each side than the mesh's opening and stops 0.8 short of its top.
  All of it is the mesh's word, not a measurement of the printer.
- **The two outlet brackets are identical and interchangeable** (owner, 2026-12-09).
  Pinned by `test_outlet_brackets_are_interchangeable`.

## Open

- **Gravity vents: not designed.** Details and what is undecided:
  [`../k2-plus-mods/rear-exhaust.md`](../k2-plus-mods/rear-exhaust.md), Gravity vents.

## Fit, as printed

- Test cutout piece (round-boss, 29-deep iteration, printed by 2026-12-09): "good. The fit is a little loose but
  acceptable" (owner). It speaks for that iteration only.

## Drawn

- The default build is the thin cutaway shell, 29 deep, friction-lip joint, no port posts (owner, 2026-12-09); below.
  The first design, 56 deep with the outlets inside and the port posts, is still drawn with `D = 56`, `outlets = "inside"`, `posts_on = true`.
- Shell 311.2 x 171.8 x 56 (first design), flat face on the bed, open side up; the printer's back panel closes it.
- Chute between two full-depth ribs, 44.76 apart: the inside of the chute cover on the printer today.
- Below the chute hole each rib is open but for one fin, 1.3 thick, leaning 45 degrees into the chute over the recess.
  A piece that strays past it sits in the plenum until it is cleared out.
- Recess: a 76 mouth in the pill's floor, shoulders sloping about 49 degrees to a 42 throat 20 below, radius 5 at each turn.
- Door: 2 x 45.4 plate through the flat face, 2 into each side wall; its lip stops it against the face.
- Below the door, 12 of U-section for whatever hangs there.
- First design only: a solid post, 24 across, at each port centre, in the fan hub's shadow (owner chose pin plus magnet, 2026-12-06).
  Its end stops 0.3 short of the panel; a pin 2.7 tapering to 2.4 stands 3 past the rim into the hole at the grille's
  centre, and an 8 x 3 magnet pocket sits 6.7 outboard of it. What else on the back takes a screw:
  [`../k2-plus-mods/rear-exhaust.md`](../k2-plus-mods/rear-exhaust.md), Screw points.

![port post](out/port-post.png)

Magnet seats (2026-12-09): each rim magnet sits in a short seat at the panel face, 4.4 deep, outside the rim as 1503481 does, hung on a 45 degree corbel that grows from the wall's outer face (`mag_seat = "ear"`; each ear stands 8 past the rim). `corbel` draws the same seat inside the wall; `column` is the old full-depth post. Shell 151.9 cm³ with 8 mm columns, 145.4 with 6 mm columns, 141.3 with corbels or ears (measured from the model).

![magnet seats](out/magnet-seats.png)

## Shallower, outlets proud (drawn 2026-12-07, not chosen)

Two depths, each beside 1503481's own stack, with the outlets standing out from the face on hoods as its ducts do; posts left off.
29 is 1503481's body; 48.4 is its falling chute, 46 inside, plus our face. The recess and door set no depth.
The model's default was 56 with the outlets inside until 2026-12-09; it is now the cutaway below (`outlets`, `posts_on`, `D`, `joint`).
Drawn by `depths.py`, which reads 1503481's 3MFs from a folder given to it; they are not kept here.

![shell depths](out/shell-depths.png)

Disliked (owner, 2026-12-07): the outlets sit too far from the panel. Flat face, same outlets: 4 behind each for the riser plus 48 of outlet puts the floor at 52, the outlet's front wall in the face; drawn beside the 56:

![52 against 56](out/shell-52-vs-56.png)

Thin shell with flat outlet brackets (2026-12-07, drawn, not chosen): at 29 deep, the outline raised flat to the pill's top over each port, and on each a flat bracket: 1503481's outlet (63 x 48 outside, 1.85 wall, 4 to 52 out from the panel, mouth at y 80) standing straight up from a 3 floor that lies on the raised top, no tapers. The flared inserts drawn before it were too bulky (owner, 2026-12-07).
Two M3 self-tapping screws hold each one, inside the outlet 26.5 each side of the port centre, driven down its mouth into a 6 x 12 pad under the raised top (pilot 2.6, hole 3.6). Outside the outlet there is no room on the right: the chute's cover stands 3 from the outlet's wall.
Air rises through an opening in the top and floor, the outlet's inside as far as the shell runs (59.3 x 20 less the pads): about 1,000 mm², against the outlet's own 2,630 and a port's 6,360 (computed from the model). Past the face the floor closes the outlet. Brackets print floor down, no overhang. `outlets = "bracket"`; in the 3D view, to the right of the 56.

![raised outline](out/raised-outline.png)
![outlet brackets](out/outlet-brackets.png)
![bracket screws](out/outlet-bracket-screws.png)
![brackets as they print](out/outlet-brackets-print.png)

Cutaway (2026-12-08; the default build since 2026-12-09): the same thin shell, and under each outlet a window cut in the back (the flat face on the bed) 30 down from its upper edge, so the 23 of outlet past the back draws air. The bracket becomes a box with no floor over that window, open up into the outlet. The top's opening runs through the corner into the window. The two top screws and their pads stay; a pad keeps the top beside it, out past the outlet's wall, so it stays attached once the back is gone.
Air into each outlet, by hand from the model's sizes: the window's 1,610 mm² plus the top's 1,140 makes about 2,750, against the outlet's 2,630 and the bracket's 1,000.
The flat bracket is dropped; the cutaway goes on, simplified to fewer fasteners and a friction fit, in ASA or ABS (owner, 2026-12-08).
Plastic, solid volume, shell and both brackets (measured from the model): flat bracket 195, lap 207, lip 202, friction 196, friction with thin lip 198 cm³.

| Joint | How it meets the back | Fixing |
|---|---|---|
| Lap (`joint = "lap"`) | the window is the box's inside; a 9 x 3 flange round its sides and bottom lies on the back | four M3 self-tappers through the flange and the back into 8.6 bosses inside, 8 deep |
| Lip (`joint = "lip"`) | the window is the box's outside plus 0.3; the walls pass through the back and 6 on, inside a 3-thick lip that stands up from the back's inner face | four M3s through the box's side walls into the lip, driven from inside the box before the shell goes on; or solvent weld |
| Friction (`joint = "friction"`) | the window is the box's outside, line on line; the walls pass through the back's 2.4 and stop at its inner face | the two top screws only; acetone weld if wanted. Contact 2.4 deep round three sides |
| Friction, thin lip (`joint = "friction_lip"`) | as friction, the walls 3 further in, inside a 1.2 x 3 lip round the window | the two top screws; acetone weld. Contact 5.4 deep, and the lip stiffens the cut edge |

The lip prints upright on the shell; the lap's bosses do too. `outlets = "cutaway"`; in the main 3D view, lap then lip; the two friction joints side by side in `out/k2-rear-exhaust_outlets_3d.html`.
Fit: friction, not a machined press fit. The box is drawn at the window's size, nothing over or under; sanding or an acetone weld finishes it, or a second bracket a hair over (+0.1 a side) is sanded down to a close friction fit (owner, 2026-12-08). Unproven, so a gauge slice of the window and box prints first (below).
Screw bosses: a 6 round boss round each pilot, hanging 12 from the top, not a solid block; wall strength over bulk (owner, 2026-12-08). Friction, thin lip, measured from the model: 195.1 cm³ solid, shell and both brackets.
Screw corners (2026-12-09): each screw sits in the outlet's corner, 3.15 from the side and the front wall; the floor and the shell's top keep a triangle there, 13 along each wall. Under the bracket's, a gusset narrowing at 45° into the corner; under the shell's, the same triangle hanging 7.65, its underside 45° from the top wall. The round boss stays for the gauge (`boss = "round"`).
Where the bracket and risers bear on the shell: an R4 fillet in the inside corner of the raised top and the back, beside each window; and each side of the box a gusset as thick as the lip (1.2) in line with the lip's side, 15 up the raised top from the back, its face falling 45° into the lip's open end, lip and gusset one web (`top_fillet`, `side_gusset`). Both grow up from the back as the shell prints.

![screw bosses, panel side](out/screw-bosses.png)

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

### Bracket print pose (printed once, on the test plate)

Mouth on the bed, so the risers' faces stand upright, with the box's bottom-front corner ramped (`ramp`, friction
joints only) and a 0.6 chamfer round the mouth (`mouth_ch`). No flat roof: "it need not be printed with a horizontal
overhang at all" (owner, 2026-12-08). The full brackets and the test plate print the same way.

![brackets as they print](out/bracket-print-pose.png)

![outlet cutaway](out/outlet-cutaway.png)
![friction joints cut](out/outlet-joint-section.png)

## Pencil

Every position is from 1503481's mesh, unchecked on the printer; a millimetre off at the ears or ports is a reprint.

| Dimension | Value | Source | A wrong guess costs |
|---|---|---|---|
| Throat | 42 | the printer's chute opening is 46 x 42 (mesh); a purge piece is "no more than 15mm diameter on the high end (and probably less than 10mm on average)" (owner's estimate, 2026-11-30) | a jam above the door; a reprint to widen |
| Recess | 76 mouth, 20 deep | agent | too shallow or narrow: pieces rest on the floor; too deep: the foot meets what is below |
| Door clearance | 0.3 a face and edge | agent | a door to sand, or a loose one that leaks |
| Magnets | 6 x 3, four on the rim (6 mm: owner, 2026-12-07; 3 thick: agent) | pencil | a thicker magnet stands proud of the rim and holds the rim off the panel: deepen `mag_h` |
| Grille centre hole | about 3.2; the pin is 2.7 at its base | 1503481's magnet body uses a ~2.7 pin; the hole's size is unread | too small a hole: the pin is trimmed with a knife; too large: it locates loosely, nothing more |
| Chute side | right of centre seen from behind | mesh | a reprint: the shell mates one way round |
| Right port's edge | x 60 if the opening is the mesh's 90 circle | mesh | the right rib stands 2.9 to 5.3 inside it, and the port leaks into the chute: the chute jogs left, as 1503481's cover does |

## Fits

| Pair | Fit | Clearance |
|---|---|---|
| Door in its slot | slip, loose | 0.3 a face, 0.3 an edge (pencil) |
| Shell on the panel | the rim is the one clamp surface; magnets sit 0 to 0.2 under it | unproven |
| Pin in the grille's centre hole | slip, loose; locates only | unproven: hole size unread |
| Post end on the panel | none: it stops short | 0.3 |
| Outlet bracket on the raised top | flat on flat, screwed: the raised top is its clamp surface | screw 3.6 in the floor, 2.6 pilot in the pad (pencil) |
| Cutaway box in its window, thin lip | friction: line on line, finished by sanding or acetone; or +0.1 a side sanded down (interference by design) | 0; unproven, the gauge |

Gauge before any full print: the foot alone (ribs, recess, slot, stub) with the door.

## Overhangs

None on the bed: every wall, rib, groove, notch and pocket stands upright; the door prints waste side down.

## Not drawn yet

- How the outlet sleeves join the shell (one piece on fins, or dropped-in sleeves); the grey ones are stand-ins.
- The seal between rim and panel, the lids, the face's edge (square now), and what hangs below the door.
- The two chute screws: 3.6 holes run the full 56; a long screw or a recessed seat is undecided.
