# HALMET alarm box

Related: [`firmware/halmet`](https://github.com/mark-brannan/symphony/tree/main/firmware/halmet), [`reference/halmet_firmware.md`](https://github.com/mark-brannan/symphony/tree/main/reference/halmet_firmware.md), [`diagrams/electrical/chart-table-cabinet.drawio`](https://github.com/mark-brannan/symphony/tree/main/diagrams/electrical/chart-table-cabinet.drawio)

Purpose: hold the HALMET's alarm buzzer and the XY-MOS trigger board that switches it on a vertical engine-room bulkhead,
with the board dry and the buzzer loud. The buzzer hangs face down in the open, under the board's compartment. No seal.
It is drawn to follow [`halmet-piezo-pod`](../halmet-piezo-pod/README.md), whose box blocks too much sound; the
[wiring](../halmet-piezo-pod/README.md#wiring) is the same and stays there.

![mounted, from below, cut on the centre line, and with the cover off](out/halmet-alarm-box_assembled.png)

## Status

- [x] Base, cover and fit gauge: `model.py`, tests, 3MFs, views
- [ ] **Look at the buzzer: where are its sound holes?** This box is drawn for holes in the round side. That is an agent's
      inference, and nobody has looked. Holes in the face would favour concept A of
      [workshop#44](https://github.com/mark-brannan/workshop/pull/44), sound out the front, which shares this board compartment.
- [ ] Print the gauge, then the box. Neither is printed, and nothing here has been listened to.

## Going together

![the cover hooks on the shelf's front edge, tilts home and takes one screw](out/halmet-alarm-box_cover-fit.png)

| Step | With |
|---|---|
| Base to the bulkhead, through the two side tabs; reached with the cover on | two #8 or M4 pan heads |
| Board into its seat, terminals down | two M2.5 x 5 self-tapping |
| Buzzer up against the shelf, leads toward the bulkhead; reached from below with the cover on | two M3 x 8 into M3 x 4 heat-set inserts |
| 12 V pair and signal wire up through the left holes, buzzer leads through the right; each side tied to its staple | ties up to 4.8 wide |
| Cover hooked, tilted home | one M3 x 8 into an M3 x 4 heat-set insert |

Leave a loop in the cables below the box, so water drips off it. The cable holes are also the drain.
Water running down the bulkhead falls from the base's ledge onto the roof, then off the cover's lower edge, 3 below the shelf.

## Known, and from what

The board's and buzzer's calipered numbers are in [`parts.md`](../../parts.md). What is still pencil, and what it costs if wrong:

| Pencil | Drawn as | From | If it is wrong |
|---|---|---|---|
| Sound holes | not drawn | nothing on record | in the face: concept A instead |
| Ear hole pitch | 40 | by eye | 0.5 off, and the M3 screws do not both start: open the ears with a drill, or reprint the base. The gauge shows it |
| Ear hole diameter | 3.2 | a guess | under 3, open the ears with a drill |
| Board's hole pitch | 13.2 | scaled off a photo | 0.5 off, the small screws bind; the rim still locates the board. The gauge shows it |
| Board's height | 12 | seller listings | 5 more still clears the cover |
| Buzzer's height | 15 | by eye | nothing: it hangs further down |
| Ear tip radius | 3.5 | by eye | nothing |
| Cables and leads | 6 mm holes | no cable on record | the holes are drilled out, to 6.5 at most on the left |

## Fits

| Pair | Fit | Clearance | Held by |
|---|---|---|---|
| Cover on base | slip | 0.3 a side; 0.4 at the hook | hook below, screw above; geometry blocks every direction |
| Board in its rim | slip | 0.3 a side | two M2.5 screws; geometry blocks every direction |
| Buzzer on the shelf | flat face | none | two M3 screws; geometry blocks every direction |

Along the cover's screw one face stops the cover: its back edge, on the base plate. The post stands 0.3 short of the front.
The cover's screw is off to the right, so the cover goes on one way round; a test seats the printed meshes and fails on the mirror image.
The buzzer's weight pulls on its inserts the way they went in, a few tens of grams on two M3 inserts; nothing here has tested the engine's shaking.

## Fit gauge

![the shelf and the hook as they fit, and all five slices as they print](out/halmet-alarm-box_gauge.png)

Five slices of the model, one object each in `out/halmet-alarm-box_gauge.3mf`: the board's seat with its screw holes; the shelf with the
buzzer's inserts and the cable holes; the cover's half of the hook; the end of the post with the cover screw's insert; the cover round its
screw hole. 18 cm3 against the box's 32. The post's end prints upright here and leans 19° in the box, so its hole may come out rounder than the box's.

## Print

PETG, as the pod before it. Base back down, cover front down, no supports. What hangs, each on rung 1 (prints bare):

| Overhang | Span |
|---|---|
| Tie staples' roofs | 5 |
| Crowns of the cable holes and the buzzer's insert holes | 6 and 4, round |

The bosses over the buzzer's inserts stand on 45° slopes, and the hook's faces lean 45°.
`shop build` also names a thin tip on the post, whose slanted end thins to an edge at one side, and the 0.8 floor under the board's screw holes. Both are as drawn.

Soft edges offered, none added: a fillet at the post's foot (strength), and one where the shelf meets the back plate (strength).
