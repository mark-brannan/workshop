# K2 drag chain link

Symphony: none yet

Purpose: one replacement link, with its clip, for the K2 Plus toolhead drag chain, which has one broken link and sags.

The model is a published one, unchanged: drofmij's "K2 Toolhead Drag Chain Link V2",
[Printables 1704451](https://www.printables.com/model/1704451-update-v2-k2-toolhead-drag-chain-link), CC BY-SA 4.0.
`ref_k2_chain_link_v2.stl` and `ref_k2_chain_clip_v2.stl` are its two V2 files; `model.scad` only places them on the bed.

## Unproven

- The listing says "K2", not "K2 Plus". Nothing has been measured on this printer's chain. The print is the fit test; the table below is what to hold calipers against first.
- The author calls it a temporary replacement and gives no orientation or support notes. 0 recorded makes on 2026-11-29.

## Numbers read from the published mesh (2026-11-29), not from this printer

| Feature | mm |
|---|---|
| Link, overall | 27.5 x 17.5 x 15.0 |
| Pitch, pin centre to socket centre | 16.02 |
| Pin | 4.8 diameter, 1.75 long each side, one side cut flat |
| Socket | 5.25 through |
| Outer width | 17.5 at the wide end, 14.0 at the pin end |
| Gap the pin end enters | 13.5, so the link flexes 0.5 to snap in |
| Channel inside | 10.0 wide, 13.0 high, open top |
| Clip | 7.75 x 19.0 x 3.8 |

## Compared with a link used on a K2 Plus (2026-11-29)

jpabuyer's "K2 Plus Drag Chain", [Thingiverse 7049040](https://www.thingiverse.com/thing:7049040), CC BY-SA, is photographed as a whole chain on a K2 Plus, joined to the stock end piece at the toolhead.
Its joint agrees with this link's within 0.6 mm: evidence, not proof, that this link fits the K2 Plus chain.
Read from its `chain-K2Plus.3mf` with the slicer-added parts joined and cut; the file is not kept here.

| Feature, mm | This link | jpabuyer's |
|---|---|---|
| Pitch | 16.0 | 16.9 |
| Pin diameter | 4.8 | 5.0 |
| Socket | 5.25 | 5.2 |
| Pin-end body width | 14.0 | 14.0 |
| Gap the pin end enters | 13.5 | 14.1 |
| Width over the pins | 17.5 | 17.1 |
| Channel inside, wide | 10.0 | 11.0, 9.6 at its gussets |
| Overall | 27.5 x 17.5 x 15.0 | 30.2 x 18.1 x 14.3 |

jpabuyer's has an open top and no clip; its file holds 40 links, 1.6 cm3 each.

## Print

- Pose: as published, link floor down, clip flat.
- Material: the author printed PETG and advises ABS or ASA; the chain lives in the chamber.
- Overhangs: the two pins and the clip pockets are the author's shape, left as published. `shop build` warns of none.

## Files

- `out/k2-drag-chain-link_scad.3mf`: two objects, `chain-link` and `chain-clip`.
