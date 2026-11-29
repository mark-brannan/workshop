# K2 chain cover with tube holder

Symphony: none yet

Purpose: hold the filament tube on its way into the K2 Plus toolhead, where ASA-CF has broken inside it. It replaces the stock cable chain cover.

The model is a published one, unchanged: Robertoooo's "Creality K2 Plus cable chain cover with tube holder",
[Printables 1211984](https://www.printables.com/model/1211984-creality-k2-plus-cable-chain-cover-with-tube-holde), CC BY 4.0.
`ref_cable_chain_cap_v05.stl` is its mesh; `model.scad` only places it on the bed.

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
- Overhangs, left as published:
  - Two flanks slope 24° from the bed, 22.4 and 24.2 mm out. The author sliced it with supports.
  - A ring 0.35 thick stands on two screw bosses, under one line; `shop build` warns of it.

## Files

- `out/k2-chain-cover_scad.3mf`: one object, `chain-cover`.
