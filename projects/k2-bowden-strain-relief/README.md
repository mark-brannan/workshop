# K2 tube strain add-on

Symphony: none yet

Purpose: hold the filament tube straight above the K2 Plus extruder's connector, where ASA-CF has broken inside it. It sits under the stock toolhead cover.

The model is a published one, unchanged: Robertoooo's "add-on to prevent extruder bowden connection damage v2",
[Printables 1208583](https://www.printables.com/model/1208583-creality-k2-plus-add-on-to-prevent-extruder-bowden), CC BY 4.0.
`ref_bowden_strain_remover_v2.stl` is its ready-to-print file; `model.scad` only places it on the bed.

## Unproven

- Nothing has been measured on this printer. The print is the fit test.
- Makers found the tube hole tight and several drilled it out. 11 recorded makes on 2026-11-29.

## Numbers read from the published mesh (2026-11-29), not from this printer

| Feature | mm |
|---|---|
| Overall | 24.0 x 24.0 x 7.5 |
| Tube bore | 4.4 through, 7.5 long |

## Print

- Pose: as published, plate down, collar up.
- Overhangs, left as published: flat groove ceilings; `shop build` warns of 2.5 mm, one end free. Makers print it unsupported.

## Files

- `out/k2-bowden-strain-relief_scad.3mf`: one object, `bowden-strain-relief`.
