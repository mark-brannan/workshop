# K2 Plus Y

Purpose: feed the K2 Plus from the spool and from the CFS through one PTFE run, with no swapping. The spool
(ASA-CF now, maybe TPU later) takes the straight leg; the CFS, via the vertical buffer, takes the curved one.
Two zip ties wrap it onto adhesive tie mounts (Mounting). Printables 1166317 does not hang: its designer screws it to the back panel
through a printed screw adapter on an M3 × 35 (the page, read 2026-12-08). Why our own Y and not a published one:
[small-mods.md](../k2-plus-mods/small-mods.md), the Y row.

No PTFE runs through the merge: the two paths share one 2.5 mm bore there. The PTFE runs on through the fittings,
deep into the body, to where the legs crowd (inlets about 30 mm in), and the outlet's runs back to just past the merge,
so the filament rubs about 33 mm of printed bore, through the merge only. One part, `y-coupler`
(`out/k2-plus-y_scad.3mf`). A printed-bore variant (PTFE stopping 3 mm past each fitting, about 95 mm of printed bore)
was dropped, with its marking rings, after the 2026-12-04 print (owner, 2026-12-08: "I only want the one with a deep seat").

## Shape (from the meshes, 2026-12-01)

- Paths after [Printables 1166317](https://www.printables.com/model/1166317) (CC BY-NC; shape redrawn, no mesh
  used): 2.5 mm bores, one straight end to end, one merging into it tangentially.
- Curved leg: a 100 mm radius arc turning 25°, then 13.5 mm straight to its socket. 1166317 puts its inlets 11 mm
  apart; two M10 fittings need more, so the sockets sit 15 mm apart, as on
  [Printables 1109060](https://www.printables.com/model/1109060). The body is 98.5 mm long, against 1166317's 80 mm.
- Body: 7.5 mm round tubes (1.6 mm round the 4.3 PTFE pocket), swelling over 6 mm into 13.4 mm bosses (1.6 mm
  round the M10). Each tube stands on a 1.6 mm keel, its underside leaning in to it at about 55°, on a 0.6 mm
  flange 6 mm wide. The bore sits 6.6 mm up, so the bosses' undersides are cut flat at the bed, 1.5 mm under the
  thread. A 1.2 mm web fills the crotch from the merge to just past tie B; upstream of it the inlets stand free.
  Two tie grooves (Mounting). 8.9 cm³ (2026-12-09; 10.5 with solid 6 mm feet and 2 mm bosses, 10.9 with the slits). Walls were 3 mm and more (10 mm tubes, 16 mm bosses,
  8 mm foot, 17.5 cm³) until 2026-12-08, when the owner found it "nice and heavy but ... too thick".

## Fits (all pencil)

| Pair | Fit | Number | A mm wrong does |
|---|---|---|---|
| PC4-M10 fitting in socket | thread, slip | M10 × 1, BOSL2 `$slop` 0.1, 8 mm deep | loose: tape or glue; tight: run the fitting in hard, or reprint |
| PTFE 4 mm OD in pocket | slip | 4.3 | loose: harmless; tight: sand or drill 4.3 |

- The PTFE passes through the fittings (the PC4-M10s, not the Y) into the Y's pockets: the tube went in about 30 mm
  on the printed Y (tube depth, below). The fittings bought
  (2026-12-01) are listed as "Thread 10mm, core diameter 4mm" and sold for E3D-V6 Bowden, where the tube does
  pass through: pencil, but it points the right way.
- Hex clearance: the inlet mouths sit 19.8 mm apart, centre to centre, and lean apart, so the hexes clear up to
  about 17 mm across flats. A fitting thread longer than 8 mm bottoms on the PTFE step and stands its hex proud:
  harmless.
- Tube depth, owner, 2026-12-08: deep variant, "I can get the tube in approximately 30mm (that's from the outermost
  lip of the part, not the start of the narrow bore)", the single (outlet) end, owner; model: outlet 30, straight inlet ~34,
  curved inlet ~36. Printed-bore variant: "I can see the bottom of the bore ... it clearly goes at least until that point".
- No gauge: the owner chose to print the full Ys straight off (2026-12-01).

## Print

Lying flat, as printed, ASA, epoxy plate, 5 mm outer brim. Not yet sliced since thinning; the two thick Ys were 30.9 g together, so about 10 g is expected (a guess, from volume). Every
tube section is round on top and leans in to its 6 mm foot at 45° or steeper; the bosses' undersides lean in at 47°.
The threads and bores print sideways, as on 1109060.

First print, 2026-12-01, on the `k2-wiper-y-asa` plate: both Ys let go between layers 42 and 50 and one was knocked
over. They stood 16 mm tall on a 3 mm keel (about 520 mm² on the bed each) with brim ears only at the tips. Now an
8 mm foot and a full outer brim; since 2026-12-08 a 6 mm foot, still with the full brim.

`shop build` warnings, read:
- flat overhang at z 8.73: the top facet of the horizontal 4.3 PTFE pocket. That is a round hole's roof.
- thin slivers 0.43 mm near x -17 to -24: the plastic wedge where the two 2.5 bores part. The slicer drops its first
  sliver, so the merge slot prints about 1 mm longer. Harmless.

## Mounting

Two zip ties onto two adhesive tie mounts (owner, 2026-12-08). Each tie wraps the tube, and the mount under the foot;
a 5.2 mm groove, 0.4 deep, keeps it from sliding (ties up to 4.8 wide), leaving 1.2 mm over the PTFE pocket. Tie A
wraps the outlet waist, 5 mm past the merge; tie B wraps both legs together 40 mm upstream, its groove turned to split
the angle between them and flat across their tops. The loop holds the whole section, and nothing is cut through the
foot. Slits through the foot (af10436) were dropped on 2026-12-09 (owner: "wrap the tubes"): each tie held only the
2 mm strip under its slit, the slit left a 5.5 mm flat roof under the tube, and slit B's rounded edges missed where
the tie turned.
