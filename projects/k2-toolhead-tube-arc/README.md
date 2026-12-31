# K2 Plus toolhead tube: a long arc with no lid riser

Purpose: lead the filament tube into the K2 Plus toolhead round a wide bend, under the stock lid, because ASA-CF has
snapped inside it. Three concepts, drawn to choose from. Nothing here is a part to print yet.

![three concepts](out/concepts.png)

| | What it is | Tightest bend | Filament stretched | Swapping back |
|---|---|---|---|---|
| A, arch | a slotted guide in one piece with the chain cover; it ends above the push-fit fitting | 28.5 | 3.1% | put the stock chain cover back |
| B, sunk arch | the same guide, reaching 10 lower, into an extruder front cover that has no fitting | 41.5 | 2.1% | put the stock chain cover and front cover back |
| C, set length | no guide: the tube cut to length, held by one loose clip on the chain | 26.7 cut right, 12.2 when 10 too long | 3.3%, 7.2% | a new length of tube |

- Every bend is worked out for 40 between the fitting's mouth and the lid, which is a guess. In A and B each millimetre more or less there
  is a millimetre on the radius. C follows until about 29, then gains nothing from more room.
- Stretch is the outer skin of 1.75 filament bent from straight: 1.75 / (2 x radius). At break, ASA-CF data sheets give 2% (The Filament ASA CF)
  to 10% ([Fillamentum ASA CF10](https://fillamentum.com/wp-content/uploads/2025/01/TDS_ASA-CF10-Carbon_EN_13012025.pdf)), read 2026-12-29. Which brand broke here is not recorded.
- The clip is loose, 5.0 inside on a 4.0 tube, since the clips tried earlier pinched it (owner). A and B use it too.
- B is a bigger job than it looks. Owners call the fitting ["molded into the extruder housing and non replaceable"](https://forum.creality.com/t/extruder-ptfe-connector/25464)
  or "pressed in", so B needs a printed front cover, or a spare to cut (Creality 4001020081). Without the fitting's
  collet, something else must grip the tube; that is not drawn.
- A also takes the tube's sideways pull off that fitting, which owners report failing.

## Numbers, all pencil

| Number | mm | From | A millimetre of error does |
|---|---|---|---|
| Fitting's mouth to the lid | 40 | a guess | 1 on the radius of A and B; under 37, the arch as drawn touches the lid |
| Fitting's height | 10 | Creality's [tube replacement photos](https://www.creality.com/blog/replace-k2-series-ptfe-tube) | 1 on the radius of B only |
| Tube's centre on the chain | 19 above the fitting | the same photos and the published cover's mesh | little: the slope down to the chain |
| Chain cover's top | 20 above the fitting | the same | the guide's arm moves; the arch does not |
| Air under the lid | 3 | a choice | 1 on the radius |
| Last clip | 90 from the inlet | the same photos | changes C's right length, not A or B |

One reading would change the choice: fitting to lid, lid on. At 53 or more, A alone reaches B's 41.5.

Not checked: the guide against the frame at the ends of the toolhead's travel, and how the tube slides in the slot as the chain swings.

## Fits, once one is chosen

| Pair | Fit | Clearance |
|---|---|---|
| Tube in the guide's slot | slip | 0.4 on the diameter; makers found 4.4 tight on the [strain add-on](../k2-bowden-strain-relief/README.md), so a gauge comes first |
| Tube under the clip | slip, loose | 1.0 |
| Guide on the toolhead | the published chain cover's three screws | as published, not yet fitted here |

## Files

- `bend.py`: the bend radii. `concepts.py`: draws the picture and the 3D view, `out/k2-toolhead-tube-arc_3d.html`, a tab for each concept.
- The chain cover in A and B is Robertoooo's, [Printables 1211984](https://www.printables.com/model/1211984-creality-k2-plus-cable-chain-cover-with-tube-holde),
  CC BY 4.0, its tube ring cut off and the guide added: [k2-chain-cover](../k2-chain-cover/README.md).
