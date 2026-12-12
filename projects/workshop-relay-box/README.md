# Workshop relay box

Related: [`esphome/workshop.yaml`](https://github.com/mark-brannan/home-automation/tree/main/esphome/workshop.yaml)

One case on the bench, near the printer and its duct fan: the workshop's ESP32, a 4-channel relay board and
a duplex wall receptacle whose two sockets are switched separately. The first load is the K2's outside duct fan,
off while the chamber is held hot ([`../k2-plus-mods/rear-exhaust.md`](../k2-plus-mods/rear-exhaust.md)).

First draft, on pencil sizes. Not ready to print.

![box with stand-ins, lid off, from the front left](out/workshop-relay-box_assembly.png)
![box and lid as plated](out/workshop-relay-box_scad_pv_views.png)

## Drawn

- Box 201.8 x 116.8 x 39, floor down, open top up. Lid 2.4 with a 3 mm lip, printed outer face down, turned over onto the box.
- Logic bay (left, 75 wide): the MRD066A terminal adapter on four M2 standoffs, its long side front to back.
- Mains bay (right, 120 wide): the relay board on four M3 standoffs, then 10 for wires, then the receptacle.
- A divider, full height, between the bays; one notch at its top for the relay board's control wires.
- The receptacle screws to two piers in the box by its own strap screws. Its face comes up through a window in the lid.
  The lid carries no wire and lifts off free.
- Back wall: a gland hole for the mains cord; a notch, open at the rim, for the ESP32's USB lead.
- Left wall: two notches, open at the rim, for the sensor lead and a low-voltage pair. A wire is laid in, never threaded.
- Flat back with four countersunk M3 holes for two DIN clips (Printables 420009), heads inside under the boards.

## Wiring inside

| Relay channel | Goes to |
|---|---|
| 1 | receptacle, upper socket (link tab on the hot side broken off): the duct fan |
| 2 | receptacle, lower socket |
| 3, 4 | free; wires leave through the low-voltage notch |

The relay board's trigger jumper is set to high level, so a booting ESP32 holds every relay off.
Each load is on a normally-open contact. The fuse is an inline holder in the hot wire, inside the mains bay.
The SHT4x stays on a lead outside the case, clear of its heat.

## Pencil

| Dimension | Value | Source | A wrong guess costs |
|---|---|---|---|
| MRD066A hole centres | 58.6 x 72.9, M2 | owner, caliper ([`parts.md`](../../parts.md)) | pen |
| Relay board | 75 x 55, holes 69 x 49, M3 | agent; the board is not chosen | a reprint: the four standoffs move |
| Relay board height | under 30 above the floor | agent | nothing; 36 is there |
| Receptacle strap screws | 83.34 apart, 6-32 | the standard | nothing if the part is a standard duplex |
| Receptacle face above its strap | 9 | agent | a face proud of the lid or sunk in it; shim or a new lid |
| Receptacle face | 33.5 x 67 in a 35.5 x 69 window | agent | a window to file, or a new lid |
| Receptacle body under the strap | 27 deep, 34 x 68; 46 allowed with side terminals | agent | a deeper box: a reprint |
| Mains cord gland | PG11, 18.6 hole | agent | a hole to ream or a washer |
| USB lead notch | 14 wide, 20 deep, back wall over the board | agent; which end the USB faces is the board's turn on its holes | a notch to file |
| Self-tapper pilots | M2 1.8, M3 2.5 and 2.6, 6-32 2.8 | agent; M2 as on `esp32-mrd066a-mount` | a hole to drill out, or a stripped one |

## Fits

| Pair | Fit | Clearance |
|---|---|---|
| Lid lip in the box | slip, loose | 0.3 a side (pencil) |
| Lid lip over the divider and corner posts | clear | 0.3 and 1.3 |
| Receptacle face in the lid window | clear | 1 a side (pencil) |
| Boards on their standoffs | screwed | 6 a side for the ESP32 board, 5 from the divider for the relay board |

Along the lid screws the one clamp surface is the box's rim. The lip hangs 3 below it and touches nothing;
the receptacle's strap sits 5.1 under the lid's inside face.

The lid goes on one way round: its lip is cut for the divider, off centre, and its window is at the mains end.
The test seats the printed lid, turned over, on the printed box, and seats its mirror image to see it collide.

## Not drawn yet

- A manual off / auto / on switch for each socket.
- Any gauge. Before a full print: the relay board's corner of the floor, one pier with the strap screw, a lid corner.
- Soft edges, and anything for the printer. The build's overhang notes (the gland hole, the notches' floors) stand as notes.
