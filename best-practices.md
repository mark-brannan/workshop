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

| Practice | Source | Standing |
|---|---|---|
| A printed slide borrows the machined 30°; up to 45° prints unsupported with the profile upright | borrowed | pencil |
| Stiff arms before a steep flank: a steeper flank spreads the arms, and a bent arm lets go | borrowed | pencil |
| A narrow part for the arms to latch onto, before a taller or wider plate | here, owner 2026-12-03 | pencil |
| The arm's narrowest point is three lines wide (about 1.35 mm): solid wall, no infill | borrowed | pencil |
| A 0.3 to 0.5 mm fillet in the corner where an arm meets its band | borrowed | pencil |
| A slide meant to end tight narrows 1 to 2° along its length and wedges as it seats | borrowed | pencil |
| The profile lies flat on the bed where the part allows; on end, a bearing face overhangs | borrowed; here 2026-12-03 | pencil |
| Splits start at the narrowest point and the inside corner, and run along layer lines | borrowed | pencil |
| No seam on a bearing face | borrowed | pencil |
| Arms that wrap a wall's end: the wall is widest at the face the cartridge sits on | here 2026-12-03 | pen |
| Clearance is the printer's own, from Fit numbers; the trade's range is 0.1 to 0.3 mm a side | borrowed | pencil |

Seen here:

- 2026-12-03, nozzle wiper: printed on its end, the arm's bearing face started in mid-air and would not hold.
- 2026-12-03, nozzle wiper: the wrap-around bevel was drawn backwards three times; [a section from above](projects/k2-nozzle-wiper/out/cartridge-dovetail-section.png) shows it.

Trades against: a steeper flank or more overlap takes width from the part the arms wrap. On the nozzle wiper's jaw, 30° leaves about 0.3 mm beside the screw holes.

Being tried: [`projects/k2-nozzle-wiper/part-gauge-dovetails.scad`](projects/k2-nozzle-wiper/part-gauge-dovetails.scad), four socket-and-key pairs flat on the bed: 21°, 30° with filleted corners, 30° tapered 1.5°, and 45°. What it shows goes in the table above, dated, once it has been talked over.
