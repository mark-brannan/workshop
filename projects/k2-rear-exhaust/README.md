# K2 Plus rear exhaust shell (B1)

One shell over both rear ports and the purge chute, with a slide door at the chute's foot.
What was asked, the owner's words and every measurement: [`../k2-plus-mods/rear-exhaust.md`](../k2-plus-mods/rear-exhaust.md).
Not ready to print: this is the shape drawn to scale for the owner to look at.

![assembly](out/assembly.png)
![foot section](out/foot-section.png)
![overlay on 1503481](out/overlay-1503481.png)

## Drawn

- Shell 311.2 x 171.8 x 56, flat face on the bed, open side up; the printer's back panel closes it.
- Chute between two full-depth ribs, 44.76 apart: the inside of the chute cover on the printer today.
- Below the chute hole each rib is open but for one fin, 1.3 thick, leaning 45 degrees into the chute over the recess.
  A piece that strays past it sits in the plenum until it is cleared out.
- Recess: a 76 mouth in the pill's floor, shoulders sloping about 49 degrees to a 42 throat 20 below, radius 5 at each turn.
- Door: 2 x 45.4 plate through the flat face, 2 into each side wall; its lip stops it against the face.
- Below the door, 12 of U-section for whatever hangs there.
- A solid post, 24 across, at each port centre, in the fan hub's shadow (owner chose pin plus magnet, 2026-12-06).
  Its end stops 0.3 short of the panel; a pin 2.7 tapering to 2.4 stands 3 past the rim into the hole at the grille's
  centre, and an 8 x 3 magnet pocket sits 6.7 outboard of it. What else on the back takes a screw:
  [`../k2-plus-mods/rear-exhaust.md`](../k2-plus-mods/rear-exhaust.md), Screw points.

![port post](out/port-post.png)

## Shallower, outlets proud (drawn 2026-12-07, not chosen)

Two depths, each beside 1503481's own stack, with the outlets standing out from the face on hoods as its ducts do; posts left off.
29 is 1503481's body; 48.4 is its falling chute, 46 inside, plus our face. The recess and door set no depth.
The model's default stays 56 with the outlets inside until one is picked (`outlets`, `posts_on`, `D`).
Drawn by `depths.py`, which reads 1503481's 3MFs from a folder given to it; they are not kept here.

![shell depths](out/shell-depths.png)

Disliked (owner, 2026-12-07): the outlets sit too far from the panel. Flat face, same outlets: 4 behind each for the riser plus 48 of outlet puts the floor at 52, the outlet's front wall in the face; drawn beside the 56:

![52 against 56](out/shell-52-vs-56.png)

Thin shell with outlet inserts (2026-12-07, drawn, not chosen): at 29 deep, the outline raised flat to the pill's top over each port, a slot in that top 3 in from rim and face, and a separate insert in each: a spigot 0.3 slip in the slot, 8 below the top, flaring between y 52.6 and 64 to 1503481's outlet, 63 x 48 at 4 to 52 from the panel, straight to y 80. The right slot starts clear of the chute's rib. How an insert holds to the shell (flat to flat, or a screwed L on the edge) is next. `outlets = "insert"`.

![raised outline](out/raised-outline.png)
![outlet inserts](out/outlet-inserts.png)

## Pencil

Every position is from 1503481's mesh, unchecked on the printer; a millimetre off at the ears or ports is a reprint.

| Dimension | Value | Source | A wrong guess costs |
|---|---|---|---|
| Throat | 42 | the printer's chute opening is 46 x 42 (mesh); a purge piece is "no more than 15mm diameter on the high end (and probably less than 10mm on average)" (owner's estimate, 2026-11-30) | a jam above the door; a reprint to widen |
| Recess | 76 mouth, 20 deep | agent | too shallow or narrow: pieces rest on the floor; too deep: the foot meets what is below |
| Door clearance | 0.3 a face and edge | agent | a door to sand, or a loose one that leaks |
| Magnets | 8 x 3, six: four on the rim, one in each port post | agent | pockets to redraw before the print |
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

Gauge before any full print: the foot alone (ribs, recess, slot, stub) with the door.

## Overhangs

None on the bed: every wall, rib, groove, notch and pocket stands upright; the door prints waste side down.

## Not drawn yet

- How the outlet sleeves join the shell (one piece on fins, or dropped-in sleeves); the grey ones are stand-ins.
- The seal between rim and panel, the lids, the face's edge (square now), and what hangs below the door.
- The two chute screws: 3.6 holes run the full 56; a long screw or a recessed seat is undecided.
