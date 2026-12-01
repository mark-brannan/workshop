# K2 Plus Y

Symphony: none yet

Purpose: feed the K2 Plus from the spool and from the CFS through one PTFE run, with no swapping. The spool
(ASA-CF now, maybe TPU later) takes the straight leg; the CFS, via the vertical buffer, takes the curved one.
The Y hangs inline on its tubes, with no mount, as Printables 1166317 does. Why our own Y and not a published one:
[small-mods.md](../k2-plus-mods/small-mods.md), the Y row.

Two variants, one plate (`out/k2-plus-y_scad.3mf`), to try side by side:

| Object | PTFE stops | Printed bore the filament rubs |
|---|---|---|
| `y-printed-bore` | 3 mm past each fitting, on the step into the 2.5 bore | about 95 mm |
| `y-ptfe-deep` | inlets run in about 30 mm, to where the legs crowd; the outlet runs back to just past the merge | about 33 mm, through the merge only |

Tell them apart by the V-rings round the outlet: one is printed bore, two is PTFE deep.

![bore cut](out/k2-plus-y-bore-cut.png)
![rings](out/k2-plus-y-rings.png)

## Shape (from the meshes, 2026-12-01)

- Paths after [Printables 1166317](https://www.printables.com/model/1166317) (CC BY-NC; shape redrawn, no mesh
  used): 2.5 mm bores, one straight end to end, one merging into it tangentially.
- Curved leg: a 100 mm radius arc turning 25°, then 13.5 mm straight to its socket. 1166317 puts its inlets 11 mm
  apart; two M10 fittings need more, so the sockets sit 15 mm apart, as on
  [Printables 1109060](https://www.printables.com/model/1109060). The body is 98.5 mm long, against 1166317's 80 mm.
- Body: 10 mm round tubes, swelling into 16 mm bosses round each socket, with a keel under each tube and a 2 mm web
  in the crotch. About 15.8 cm³ each (1166317: 16.2).

## Fits (all pencil)

| Pair | Fit | Number | A mm wrong does |
|---|---|---|---|
| PC4-M10 fitting in socket | thread, slip | M10 × 1, BOSL2 `$slop` 0.1, 8 mm deep | loose: tape or glue; tight: run the fitting in hard, or reprint |
| PTFE 4 mm OD in pocket | slip | 4.3 | loose: harmless; tight: sand or drill 4.3 |

- Assumed, not checked: the PTFE passes through the fittings. If a fitting stops the tube, `y-printed-bore` has a
  3 mm gap under it and `y-ptfe-deep` can't work. Check one fitting when they arrive. The fittings bought
  (2026-12-01) are listed as "Thread 10mm, core diameter 4mm" and sold for E3D-V6 Bowden, where the tube does
  pass through: pencil, but it points the right way.
- Hex clearance: the inlet mouths sit 19.8 mm apart, centre to centre, and lean apart, so the hexes clear up to
  about 17 mm across flats. A fitting thread longer than 8 mm bottoms on the PTFE step and stands its hex proud:
  harmless.
- No gauge: the owner chose to print the full Ys straight off (2026-12-01).

## Print

Lying flat, as printed, ASA. Every tube section is round on top and leans in to a 3 mm keel, so nothing overhangs
flatter than the tube's curve. The threads and bores print sideways, as on 1109060.

`shop build` warnings, read:
- flat overhang at z 10.13: the top facet of the deep variant's horizontal 4.3 pocket. That is a round hole's roof.
- thin sliver 0.42 mm near x -22.7: the plastic wedge where the two 2.5 bores part. The slicer drops its first
  sliver, so the merge slot prints about 1 mm longer. Harmless.
