# Best practices

What the trades know about the features drawn here, and what this shop has found by trying them.
It is knowledge to weigh, for a person or an agent. None of it is a rule, and a part may depart from any line.

| Kind of text | Home |
|---|---|
| A rule of this shop | [`AGENTS.md`](AGENTS.md), Conventions |
| A procedure | [`RUNBOOK.md`](RUNBOOK.md) |
| A measured object's numbers | [`parts.md`](parts.md) |
| This printer's fit numbers | [`AGENTS.md`](AGENTS.md), Fit numbers |
| Tables with their own provenance (wire sizes, material data) | their own data repos, linked from the entry that uses them |
| What a trade does and why | here |

## Reading an entry

- **Borrowed**: from another trade or common printing practice, recalled and not tried here.
- **Here**: from a print, a gauge or a mistake in this shop, with its date.
- **Pencil and pen** are as for a measurement. Borrowed knowledge is pencil.
- Pencil moves to pen when a gauge or a print has been talked over and agreed.
- An entry is added when a real part needs it, under the name of the feature being drawn.

## Dovetail (slide-on)

A key that slides into a socket along one axis and cannot pull off across it. Angles are measured off the direction the joint is pulled apart.

| Trade | Flank angle | Why |
|---|---|---|
| Wood | 7 to 9.5° (a slope of 1:6 to 1:8) | It is glued; a steeper flank splits the thin tips across the grain |
| Machine slide | 30° (60° to the base) | It carries a load, and a strip pushed into one side takes up the play |
| French cleat | 45° | Gravity pulls it into the wedge, so it locks tighter under load |

| Practice | Source |
|---|---|
| A printed slide borrows the machined 30° | borrowed |
| Slide axis vertical: every layer holds the whole profile, and no flank overhangs | borrowed |
| Slide axis horizontal, pull-apart vertical: a flank overhangs by its own angle, so 45° is the limit | borrowed |
| Slide axis and pull-apart both horizontal: a flank lies its own angle off the bed and needs support | here 2026-12-03, pencil |
| Stiff arms before a steep flank: a steeper flank spreads the arms, and a bent arm lets go | borrowed |
| A narrow part for the arms to latch onto, before a taller or wider plate | here, owner 2026-12-03, pencil |
| The arm's narrowest point is three lines wide (about 1.35 mm): solid wall, no infill | borrowed |
| A 0.3 to 0.5 mm fillet in the corner where an arm meets its band | borrowed |
| A slide meant to end tight narrows 1 to 2° along its length and wedges as it seats | borrowed |
| Splits start at the narrowest point and the inside corner, and run along layer lines | borrowed |
| No seam on a bearing face | borrowed |
| Arms that wrap a wall's end: the wall is widest at the face the cartridge sits on | here 2026-12-03, pen |
| Clearance is the printer's own, from Fit numbers; the trade's range is 0.1 to 0.3 mm a side | borrowed |

Seen here:

- 2026-12-03, nozzle wiper: slide axis and pull-apart both horizontal; the arm's bearing face began in mid-air.
- 2026-12-03, nozzle wiper: the wrap-around bevel was drawn backwards three times; [a section from above](projects/k2-nozzle-wiper/out/cartridge-dovetail-section.png) shows it.

Trades against: a steeper flank or more overlap takes width from the part the arms wrap. On the nozzle wiper's jaw, 30° leaves about 0.3 mm beside the screw holes.

Being tried: [`projects/k2-nozzle-wiper/part-gauge-dovetails.scad`](projects/k2-nozzle-wiper/part-gauge-dovetails.scad), four socket-and-key pairs flat on the bed: 21°, 30° with filleted corners, 30° tapered 1.5°, and 45°. What it shows goes in the table above, dated, once it has been talked over.

## Cable-tie points

A place where a tie wraps a cord or a bundle to the part. The electrical trades use a tie mount:
a base with a closed slot the tie threads through, so the tie bends round a rounded bar, never an edge.

| Practice | Source |
|---|---|
| A tie mount's slot is a little wider and taller than the tie, and its bar is rounded where the tie bends | borrowed |
| The tie should not bend sharper than its own head allows; a tight bend at a sharp edge cuts it over time | borrowed |
| Raised points, curved underneath to guide the tie round the bend, have worked best | here, owner 2026-11-24, pencil |
| A slit, a staple (a bar over a recess) or a gentle curve; never a V arch | here, owner 2026-11-25, pencil |
| A slit's long side lies square to the tie's run, and the tie runs the way the cord does | here, owner 2026-11-14, pencil |
| A slit that does not cut all the way through a wall | here, owner 2026-11-18, pencil |
| Slits left as they are, with a roundover on every edge the tie bends round | here, owner 2026-11-25, pencil |
| A 12 mm slit for 0.47 in (11.9 mm) ties: about 0.1 mm wider than the tie | here, owner 2026-11-25, pencil |

Seen here:

- 2026-11-24: "raised, curved underneath to help guide the tie around the bend" worked best.
- 2026-11-25: "should not use V arches… slits, staples, or perhaps gentle curves".
- 2026-11-25: "I just want the slits as they are, with a roundover".

## Bridges and flat overhangs

A span printed over air between two supports (a bridge), or a flat face that starts in mid-air (an overhang).
Common printing practice is that a bridge prints if it is short, cooled hard and laid in one direction.

| Practice | Source |
|---|---|
| Short bridges print with strong part cooling and straight, taut first lines; long ones sag | borrowed |
| An overhang up to about 45° off vertical prints without support | borrowed |
| A teardrop or a diamond roof on a horizontal hole turns its top into two 45° slopes | borrowed |
| Short flat bridges sort of work, but they almost always have little problems | here, owner 2026-11-20, pencil |
| Printing slower did not stop the droop | here, owner 2026-11-20, pencil |
| Small round arches are fine; a hexagonal hole before a teardrop | here, owner 2026-11-20, pencil |
| Gussets under an overhang worked | here, owner 2026-11-20, pencil |
| A one-line skin under a hole, printed as a floor and removed after with a deburring tool | here, owner 2026-11-19, pencil |

Seen here:

- 2026-11-20: "it sorta works to do short flat bridges, but they almost always have little problems".
- 2026-11-20: "small circular arches are ok… I like hexagons over teardrops".
- 2026-11-20: "we had gussets and that definitely worked".

## Breakaway supports

Support modelled as part of the print and snapped off after: a fin, corbel or stub. Slicers do the same thing
automatically with tree and grid supports, standing a gap clear of the part and touching it through a thin interface.

| Practice | Source |
|---|---|
| Slicer supports stand about one layer height clear of the part (Z gap) so they release | borrowed |
| Contact through a few small points or a thin interface, not along a whole face | borrowed |
| Teeny tiny fins out at 45°, corbels in effect | here, owner 2026-12-02, pencil |
| One fin before many; about 0.5 mm clear of the part, touching it at small ribs | here, owner 2026-12-03, pencil |
| About 1 mm clear rather than 0.5 mm | here, owner 2026-12-03, pencil |
| Thin fins turned to spaghetti | here, owner 2026-12-03, pencil |
| Fins need breaks so air can flow | here, owner 2026-11-18, pencil |
| Gussets, where they can stay, over fins | here, owner 2026-11-19, pencil |
| A fin stands on a full brim, a painted brim or a modelled brim of its own; mouse ears are for other parts of the model (maybe), never for the fin | here, owner 2026-12-06 |

Seen here:

- 2026-12-03: "A single breakaway fin… better than many fins. ~0.5mm away from the part, with small ribs".
- 2026-12-03, after the print: "we probably needed to go for ~1mm instead of a half".
- 2026-12-03: the fins "turned into a little spaghetti".
- 2026-12-06, after the k2-wiper-bowden-relief plate mostly failed on brim ears: "Fins need a full brim or a painted brim or a modeled brim, mouse ears are appropriate to other parts of a model (maybe) that are not the fins themselves".

Mismatches, named and not settled:

- Gussets or fins: "gussets are supperior" (2026-11-19).
- Gussets or fins: "Fins are probably going to work the best" (2026-11-20).
- 45° tilt: "deformed holes and a wonky top" (2026-11-11); "useful for strength" (2026-12-03).

## Fillets and soft edges

A rounded or bevelled edge in place of a sharp one. Machining and moulding round inside corners because a sharp one
concentrates stress where cracks start, and round outside edges for the hand and to stop chipping.

| Practice | Source |
|---|---|
| An inside corner with a fillet carries more load than a square one; cracks start at the sharp corner | borrowed |
| Moulded parts keep a near-even wall, so an inside radius follows the outside one less the wall | borrowed |
| A downward-facing edge takes a 45° chamfer; a fillet there goes flat at its foot and overhangs | borrowed |
| Fillets in the walls are wanted almost everywhere | here, owner 2026-11-19, pencil |
| A good fillet can shorten a wall | here, owner 2026-11-19, pencil |
| A good fillet at a wall's foot before a buttress | here, owner 2026-11-26, pencil |
| Round any hard outside edge a hand might touch | here, owner 2026-12-02, pencil |

Seen here:

- 2026-11-29: a square inside corner within a rounded outside corner left the corner "clipped an open".
- 2026-11-26: "buttress looks too extreme, why not just a good filet at the bottom?"

## Lead-in chamfers

A small bevel at the mouth of a hole, a socket or the end of a pin, so the mating part finds its way in.
Machinists put one on nearly every pin and bore for that reason, and on screw holes so the thread starts clean.

| Practice | Source |
|---|---|
| A chamfer at the mouth of a bore and the end of a pin guides them together and protects the edge | borrowed |
| A chamfer on a spigot | here, owner 2026-11-29, pencil |
| A chamfer on a display cutout takes up differences between boards | here, owner 2026-11-25, pencil |

Seen here:

- 2026-11-25: the display cutout chamfer, "to help with fitment… differences in boards".

## Printed holes and screws

A hole printed for a screw, a self-tapping screw or a heat-set insert. Common printing practice is that a vertical
hole prints undersize, since each layer's outline is a polygon and the plastic pulls inward at the curve.

| Practice | Source |
|---|---|
| Vertical holes print small; a clearance hole is drawn larger than its nominal and gauged | borrowed |
| A heat-set insert boss is about twice the insert's outer diameter, so it does not split | borrowed |
| A self-tapping hole is about 80 to 90% of the screw's major diameter | borrowed |
| M2 drawn at 2.2 mm would not pass even after reaming | here, owner 2026-11-19, pencil |
| M3 holes too small | here, owner 2026-11-13 and 2026-11-20, pencil |
| Bosses short: the insert's height, no more | here, owner 2026-11-13 and 2026-11-18, pencil |
| Blind holes keep one or two floor layers, so nothing pokes through | here, owner 2026-11-29, pencil |
| An ASA-CF boss popped off the floor under an M3 | here, owner 2026-11-29, pencil |

Seen here:

- 2026-11-19: M2 at 2.2 mm would not pass, even reamed.
- 2026-11-29: an ASA-CF boss "popped… off the floor" under an M3.

Mismatch, named and not settled; perhaps material, perhaps hole type:

- Small: M2 and M3 holes printed small (2026-11-13, 11-19, 11-20).
- Big: "too big for m2.5 and self-tapping… a little loose for m3" (2026-11-21).
- Big: PETG holes "usually coming out a little big" (2026-11-24).

## Snap lids and clips

A lid or clip held by a flexing tab and a lip. Moulders design a snap's cantilever to bend within the plastic's
strain limit, with a fillet at its root, because that root is where it breaks.

| Practice | Source |
|---|---|
| A cantilever snap's root carries the most strain; it gets a fillet and a taper toward the tip | borrowed |
| A tab longer or thinner bends further for the same strain | borrowed |
| Borrow from existing, proven clip designs | here, owner 2026-11-11, pencil |
| Tabs that only graze the side walls let a lid slide off along its length; it needs a stop at each end | here, owner 2026-11-24, pencil |
| Two long tabs and an end stop, for engine-room vibration | here, owner 2026-11-24, pencil |
| A bottom lip can be too timid to hold | here, owner 2026-11-25, pencil |
| Tabs broke at the root; fillet them | here, owner 2026-11-25, pencil |
| Clips holding a display need a proper backing | here, owner 2026-11-26, pencil |
| A very slight chamfer or fillet inside a lid's lips adds friction | here, owner 2026-12-03, pencil |

Seen here:

- 2026-11-24: tabs "graze the side walls… could easily slide off in the long direction".
- 2026-11-26: OLED clips "EXTREMELY flimsy… need a proper backing".
- 2026-12-03: "a very, very slight chamfer/filet on the inside of the lips".

## Walls and plates

The thickness of a printed wall, web or plate. Moulders keep walls even and thin, and add stiffness with ribs
rather than bulk; printers do the same with the slicer's perimeters and infill.

| Practice | Source |
|---|---|
| Even wall thickness; stiffness from shape (a rib, a return edge) before thickness | borrowed |
| A printed wall's strength is mostly in its perimeters; a wall a few lines thick is solid | borrowed |
| 2.5 mm plates are stiff in PETG | here, owner 2026-11-13, pencil |
| 3 mm at most; 2.5 mm for most flanges | here, owner 2026-11-19, pencil |
| 1.5 or 2 mm is thick enough | here, owner 2026-12-03, pencil |
| Hollowing is better left to the slicer's settings than modelled | here, owner 2026-11-14, pencil |
| Strength comes last, once the shape works | here, owner 2026-11-13, pencil |

Seen here:

- 2026-11-13: "2.5mm plates are pretty damn stiff in petg".
- 2026-11-19: "3mm MAX. 2.5 for most of the flanges".

The three thicknesses above were said on different days, for parts not recorded here; none is marked as replacing another.

## Mounting boards

How a circuit board is held in a printed part. Electronics enclosures stand a board on standoffs at its mounting
holes, clear of what pokes through underneath, and often locate it by its edges in a slot or a ledge.

| Practice | Source |
|---|---|
| Standoffs at the board's holes, tall enough to clear pins and solder underneath | borrowed |
| Edge guides or a ledge locate a board; screws then only hold it down | borrowed |
| A seat helps the fit and finish | here, owner 2026-11-23, pencil |
| Standoffs clear the solder and pins under the board | here, owner 2026-11-11 and 2026-11-13, pencil |
| A cradle stops a one-screw board turning | here, owner 2026-11-13, pencil |
| Modules come out without unscrewing the lid; female-female standoffs | here, owner 2026-11-13 and 2026-11-20, pencil |

Seen here:

- 2026-11-23: "A seat is also nice… when getting a good fit and finish".

## Holding stock parts

How a bought part (a brush, a sensor, a fitting) is held as it comes. Fixture makers locate a part by its own
surfaces and hold it with as little as will do: a pocket, a clip, a press.

| Practice | Source |
|---|---|
| Locate a part by its own datum surfaces; hold it without changing it | borrowed |
| A friction fit before set screws or CA glue | here, owner 2026-11-21 and 2026-12-01, pencil |
| No cutting of the bought part to suit the print | here, owner 2026-12-01, pencil |
| Copy a proven original's profile, conservatively | here, owner 2026-11-26, pencil |

Seen here:

- 2026-12-01: "NO cutting of brush bristles… that kind of design is BEAUTIFUL!"

## Marine

Parts that live on the boat, in salt air or a bilge. The marine trade uses 316 stainless as its floor below decks,
avoids mixed metals in contact, and expects water anywhere it can collect.

| Practice | Source |
|---|---|
| 316 stainless is the standard; even 316 corrodes in a bilge | borrowed |
| Drain where water could pool | here, owner 2026-11-18, pencil |
| Watertight printed PETG failed, even at fairly low water pressure | here, owner 2026-11-17, pencil |
| A printed Stevenson screen sheds water without gaskets | here, owner 2026-11-17, pencil |
| Potting changes what the case has to do | here, owner 2026-11-20, pencil |
| No solder on field joints; connectors instead | here, owner 2026-11-13, pencil |

Seen here:

- 2026-11-17: watertight PETG "failed miserably, even with fairly low water pressures".

## Gravity flaps and their pivots

A light lid that its own weight holds shut and a small pressure lifts: a dryer vent, a backdraft damper, a car body's air vent.

| Practice | Source |
|---|---|
| A flat lid holds about 10 Pa per mm of ASA; on a leaning seat, that times the sine of the lean | borrowed (statics) |
| A counterweight past the pivot lowers the pressure, and is the adjustment after printing | borrowed |
| A knife edge in a V saddle, as on a balance, turns freer than a pin in a hole | borrowed |
| The lid lands flat on a lip with a few mm of overlap and never rubs the walls | borrowed |
| A stop ends the swing short of upright, so the lid always falls back | borrowed |
| A knife in an open V with nothing above the lid is blown out by a breath | here, owner 2026-12-10 |
| A counterweight hung below the pivot pulls the lid toward shut from every angle | here 2026-12-10, pencil |
| Friction in the pivot can still hold the lid open: check it from rest (`shop.formulas.hinge`) | here 2026-12-27, calculated, pencil |
| A counterweight above the pivot carries the open lid over centre | here 2026-12-10, pencil |

## Brims

A skirt of one or two layers round a part's first layer, so the part has more bed to hold it down.
It holds only where it is joined to the part: a brim beside the part, not touching it, holds nothing.

| Practice | Source |
|---|---|
| The brim's lines fuse with the part's first-layer outline; peel or trim it after | borrowed |
| A full brim round the whole outline for a tall or narrow foot; ears only at sharp corners | here, AGENTS.md |
| Orca's outer-only brim, gap 0.1, held the 2026-12-06 plate | here, 2026-12-06, pencil |
| A modelled brim's gap counts elephant-foot compensation twice: it shrinks the part and widens the brim's hole | here, 2026-12-07, pencil |
| A modelled brim overlaps its part by about 0.1 on each layer, measured in the g-code | here, 2026-12-07, pencil |

Seen here:

- 2026-12-07: a modelled brim at gap 0.1 printed 0.4 mm of air on layer 1 (0.15 compensation each side) and 0.1 on layer 2; the S came off its brim between layers 20 and 27.
- 2026-12-07: a modelled brim that overlaps its part is unioned into it by OpenSCAD; drawn as `breakaway_fins`, the build keeps it its own object.
- 2026-12-07: Orca's auto-arrange moved each modelled brim away from its part. `shop slice` now refuses to arrange several unplaced objects; slice a plate (`at X Y`).

## Part fan on ASA and ABS

Styrenic plastics shrink as they cool, so a strong draught curls edges and opens the bond between layers.

| Practice | Source |
|---|---|
| Part fan low on ASA and ABS, about 30% at most; more only for bridges and steep overhangs | borrowed |
| A warm, closed chamber and no draught | borrowed |
| `shop slice` caps the part fan of ASA and ABS at 30% | here, 2026-12-07, pencil |

Seen here:

- 2026-12-07: the Generic ASA @K2 Plus profile ran the fan at 80% from layer 3 on a small plate: its 40 s layer-time threshold catches every layer.

## Standing on a foot (tip ratio)

A tall part on a narrow foot is levered off the bed by the nozzle's drag or a curling layer.

| Practice | Source |
|---|---|
| Height no more than about 2.5 times the foot's mean width, or a wider foot | here, AGENTS.md, pencil |
| Over that ratio, a full brim joined to the whole outline | here, AGENTS.md |
| Turn the part so a longer face lies on the bed | borrowed |

Seen here:

- 2026-12-07: the bare wiper mount, 20 tall on a 6.5 foot (ratio 3.1), on a brim touching it only at corners; the plate went to spaghetti (which part let go first: unread).

## Mismatches without an entry

- Material: PETG the default (2026-11-19); ASA "for now" (2026-12-01).
