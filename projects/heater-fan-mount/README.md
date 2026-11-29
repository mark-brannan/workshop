# Heater fan mount

Symphony: [`diagrams/electrical/circuit-inventory.md`](https://github.com/mark-brannan/symphony/tree/main/diagrams/electrical/circuit-inventory.md)

Combustion-air booster for the diesel heater. A 3" flex duct from a deck vent screws onto the bottom,
an 80 mm fan pushes the air up, and a slotted collar is hose-clamped over the heater's bottom rim.
A PWM board in a pocket beside the fan sets the speed from a knob on the cabin face.

![box, as printed](out/heater-fan-mount_box_pv_views.png)

## Parts, all PETG

| Part | File | Prints | Volume |
|---|---|---|---|
| Box: fan socket and controller pocket | `part-box.scad` | floor down, open top up, 0.8 mm 45° chamfer round the bed edge; the round knob hole (7.5) bridges its own crown; one-line 45° webs from both sides hold up the gland hole's crown, cut it out after printing; a 3 mm square LED window right of the knob, filled with clear epoxy or CA from inside against tape on the cabin face (its 3 mm top bridges; the fill covers it) | 38.3 cm³ |
| Lid with the 76 mm collar | `part-lid.scad` | plate down | 27.1 cm³ |
| Spigot: flange and duct thread | `part-spigot.scad` | flange down | 18.3 cm³ |
| **Gauge, prints first** | `part-gauge.scad` | ring faces down | 23.5 cm³ |

Every part prints in its model orientation. The knob face prints as a vertical wall, so it shows layer lines, not the plate's texture.
The spigot's 79.6 mm square flange drops into the fan socket and sits on the floor's corners, under the fan; its thread hangs out through the floor, so the box's underside is flat (owner, 2026-11-24). The fan's own four M4 countersunk screws (35 overall, 32.5 threaded, owner) come up through floor, flange, fan and lid: heads flush in the floor, nuts on top of the lid, each (2.8 thick, owner) sunk 1 mm in a hex pocket inside a low mound, the nut level with the mound's top. The mounds sweep down concave, meet the plate flat and fall to the plate's edge, so the edge is one height all round; the plate's top edge has a 0.6 roundover. The heads are 6.7 across (owner); the countersink is 7.7.
12 V enters through a PG9 gland (16 mm hole) on the back wall, against the bulkhead.
The fan's own lead leaves its frame near the gland end and cannot wrap past the fan body or pass through the wall, so the 6 mm wire notch in the divider (open at the top) sits 23 toward the gland end (`wire_y`; its leading edge at the lead's forward edge, owner photos, 2026-11-24). Unproven against the real fan: the next print is the test.

## The gauge

![gauge](out/heater-fan-mount_gauge_pv_views.png)

| Ring | Try | If wrong |
|---|---|---|
| Left: 10 mm of the collar, slotted | drop over the heater's bottom rim | change `rim_d` (loose) or `collar_fit` |
| Right: 1.5 turns of the duct rib | screw the duct on | count 10 wire turns over a length; `pitch` = length / 10 |

## Numbers and where they came from

| Number | Value | Source |
|---|---|---|
| Heater rim, outside | ~75.4 (collar bore 76.0) | owner: a 76 bore was near a friction fit on the old part. **Unmeasured**: gauge |
| Duct wire pitch | 15, left-hand | pitch owner estimate, 15-19; hand seen on the hose (owner, 2026-11-29), was assumed right. **Unmeasured**: gauge |
| Duct ID | 76.2 nominal; real hose smaller | spigot core 76.0 / rib crest 80.0 was too big, tight only on the hose's fresh-cut end (owner, 2026-11-28); now core 75.0, crest 79.0 (`duct_fit` 1.2). **Unmeasured**: the next print is the test |
| Fan | 80 x 80 x 25, holes 71.5 square, bore 76 | GDA8025 IP68 vendor drawing; thickness ~24.5 owner; holes match an earlier test print. Width and corner radius **uncalipered** |
| Fan socket | 82.0 square (`fit` 1.0 each side); box 127.6 x 86.0 outside | at 80.8 (printed 80.7) the fan was too tight (owner, 2026-11-29); where it bound is not recorded. 80.8 had stood since the first model; rounding the socket corners to radius 4 (2026-11-28) took 1.65 off the centre-to-corner reach, 57.13 to 55.48, so a fan corner sharper than radius 2.6 no longer entered. The screws locate the fan, not the socket. The flange stays 79.6 (`flange_fit` 1.2), so the printed spigot still fits; a lid printed for the 85.8 box bolts on 0.6 shy of the edge all round. **Unproven**: the next box print is the test |
| Controller | 1803BK PWM board, 32 x 32 (35 with break-off edge), holes ~26 square | owner, 2026-11-18, approximate (board ~32 x 32, holes ~26 centre to centre); 35 and an 8 mm pot hole from the listing. Board holes and LED window seemed good on the print (owner, 2026-11-28) |
| Knob and LED | knob skirt 15.5 across; LED about 8.5 from the module's edge, right of the knob seen from the cabin | owner, 2026-11-23 |
| Pot shaft above the board | 7 | **estimate**; seemed fine on the print (owner, 2026-11-29) |
| Pot shaft across the board | centred | owner: the knob is centred on the module, so knob, standoffs and pocket share one centre line; pocket 40 wide |
| PG9 gland | thread 15.2, hole 16 | catalogue typical, **unmeasured**; the 16 hole seemed fine on the print (owner, 2026-11-29) |
| Socket and back pocket corners | radius 3: outside radius 5 less the 2 wall (were 4 and 6) | the wall keeps its thickness round the corner (2.01 on the mesh). The fan binds at the socket's rounded corners, primarily; the printed 80.7 box with radius 4 was really close, a little tight, and went in after a light scrape of a few edges (owner, 2026-11-29). Centre to corner is now 56.74, was 55.48: 1.26 more on the diagonal, 0.6 more each flat. Fan's own corner radius **unmeasured** |
| Spigot flange | 79.6 square, corners radius 5, 0.6 chamfer on the edge that enters the socket first (its top as printed), 0.8 on the bed edge | owner, 2026-11-29: a little more corner radius and a lead-in chamfer. Radius 5 leaves 1.26 of flange outside each M4 hole on the diagonal |
| First print, as printed | box 85.8 outside (drawn 85.8), socket 80.7 (80.8); lid 86.7 (85.8); flange 81.1 / 80.7 (80.4) | owner, caliper, 2026-11-29. The box has a 0.8 bed chamfer and came out true; the lid and flange had none. Both now have it, and the flange is 79.6 |
| Box height | 30.0: floor 2, flange 2, fan 25, 1.0 over the fan (`top_gap`) | at 29.0 the fan stood a little proud of the rim and the lid would not close, with the spigot and fan shaved to go in (owner, 2026-11-29); how far proud is not recorded. The drawn stack already had 0.5 spare over the fan's measured ~24.5, so the printed stack ran more than 0.5 tall. Nut on the 35 screw: 0.7 of thread left. **Unproven**: the next box print is the test |
| Knob wall and board pads | wall 2, was 3; board's front edge 0.5 behind it, was 1 (`board_gap`) | the pot's nut caught about one thread with the knob's washer left off (owner, 2026-11-29). 1.5 more thread through the wall; the pot's thread length and pitch are **unmeasured**. The pocket's front outside corner now has the radius-3 inside corner too, wall 2.02 on the mesh |
| Fan-wire notch | 6 wide, 4 down from the rim, 23 toward the gland end | position from owner photos, 2026-11-24; its reach and the screw line-up seemed fine on the print (owner, 2026-11-29). **Open**: it may not be deep enough in Z (owner, 2026-11-28, hedged) |
| Lid seat | the lid closes on the box rim, 1.0 above the fan's drawn top | owner, 2026-11-29: one clamp surface per stack; before that the rim was drawn level with the fan. **Open**: the owner doubts the overall height and the lid's seal |
| Walls | 2 shell and knob face, 1.6 divider, 2.5 lid and flange | set by each wall's job; no structural load beyond the unit's own weight |
