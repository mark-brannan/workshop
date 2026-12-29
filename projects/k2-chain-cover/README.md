# K2 chain cover with tube holder

Purpose: hold the filament tube on its way into the K2 Plus toolhead, where ASA-CF has broken inside it. It replaces the stock cable chain cover.

The model is a published one, unchanged: Robertoooo's "Creality K2 Plus cable chain cover with tube holder",
[Printables 1211984](https://www.printables.com/model/1211984-creality-k2-plus-cable-chain-cover-with-tube-holde), CC BY 4.0.
`ref_cable_chain_cap_v05.stl` is its mesh; `model.scad` places it on the bed and stands six breakaway fins under it.

## Unproven

- Nothing has been measured on this printer. The print is the fit test.
- One maker's tube kinked at the top of the ring. 4 recorded makes on 2026-11-29.

## Numbers read from the published mesh (2026-11-29), not from this printer

| Feature | mm |
|---|---|
| Overall | 65.8 x 37.45 x 18.59 |
| Tube ring | 4.8 bore, 3.9 long |
| Screws | three 3.6 holes on an L of 19.07 x 16.04; 6.6 counterbore, 7.2 deep |
| Ear | 5.0 hole, 2.67 thick |

## Print

- Pose: as published, screw heads' face down, box open upward.
- Overhangs:

  | Overhang | Rung |
  |---|---|
  | The box's end slopes 24° from the bed, 24.2 mm out, 28.3 wide | four breakaway fins; its first 2.5 mm, under 1.1 up, bare |
  | The tab slopes 24° from the bed, 22.4 mm out, 12 wide | two breakaway fins |
  | The tab's hole and the screw counterbores, 6.6 or less | bare |
  | A ring 0.35 thick stands on two screw bosses, under one line; `shop build` warns of it | left as published |

- The fins run up the slopes and end just inside the free edges, 8.4 to 10.8 apart. They stand on feet of their own, 0.94 cm³ beside
  the part's 10.2. Snap them off from below, from the open ends.
- **The gap is one layer, so `layer_h` in `model.scad` must be the slicer's layer height:** 0.2 for `shop slice asa` (as built),
  0.24 for `asa-cf`. Each fin touches the cover only at ribs 0.5 long, about every 5.
- `plates/k2-chain-cover-asa.plate` is sliced for ASA: 10.16 g, 45 min (OrcaSlicer's estimate), no warnings. In its g-code one
  empty layer lies between each fin and the cover, two in a few spots, none at the ribs.
- Pencil: the fin numbers are RUNBOOK's (Breakaway fins), not yet printed on this part.

## Files

- `out/k2-chain-cover_scad.3mf`: the cover and its fins, one object each. Keep them together: arranging moves a fin off its part.
- `plates/out/k2-chain-cover-asa.3mf`: the same, placed, with the ASA settings.
