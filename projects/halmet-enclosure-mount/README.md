# HALMET adapter plate for the 158x90x60 waterproof box

Related: [`firmware/halmet`](https://github.com/mark-brannan/symphony/tree/main/firmware/halmet), [`reference/halmet_firmware.md`](https://github.com/mark-brannan/symphony/tree/main/reference/halmet_firmware.md), [`diagrams/electrical/chart-table-cabinet.drawio`](https://github.com/mark-brannan/symphony/tree/main/diagrams/electrical/chart-table-cabinet.drawio)

Purpose: hold a Hat Labs HALMET board in Hat Labs' pre-drilled 158x90x60 mm
enclosure (SKU ECK-PW158-H). The board's two M3 slots match nothing in the box,
so a printed frame screws to the box's six holed floor bosses, rests on its
four no-hole posts, and carries two standoffs for the board. Box photos and
inside measurements: [`enclosure/`](enclosure/README.md).

![frame](out/halmet-enclosure-mount_scad.png)

![overlay](out/overlay.png)

## Status

- [x] Board geometry, from the KiCad file
- [x] Board geometry drawn against the box (`overlay.py`)
- [x] `model.scad`, tests, render, 3MF and laser DXF
- [x] Rest pads on the four no-hole posts, zip-tie slots, underside pockets over the bosses (`model.scad`, tests)
- [x] Build and test the post/tie revision; `overlay.py` draws the built DXF (`out/overlay.png`)
- [x] Raised SSD1306 display posts (`model.scad`, tests, overlay)
- [x] Hex-lightened plate replaces the open frame; every display post on solid plate
- [x] Tie points worked from above: staples replace the slot pairs that looped under the plate
- [x] Staples softened: rounded edges, flared mouths, flat roof
- [x] Punch-out fin dropped: the roof's 3.4 mm flat span bridges on its own
- [x] Print a staple, check a tie threads it and the roof bridged clean
- [x] Fit check in the box, then tune the box parameters
- [x] Final print or cut, fitted

## Known, and from what


Board coordinates: origin at the board's lower-left bounding corner, terminal
blocks on the left, USB tab on the right, component side up.

| Value | mm | Source |
|---|---|---|
| Board bounding size | 89 x 58 | `HALMET.kicad_pcb`, hatlabs/HALMET-hardware |
| Corner cut-outs | concave, radius 8.5, at three corners | same |
| USB tab | right edge steps in 6 mm above y = 24.7 | same |
| Mounting slot 1 centre | (22.75, 51.5) | same |
| Mounting slot 2 centre | (67.25, 6.5) | same |
| Slot size | 4.8 x 3.2 oval, long axis at 45 degrees, unplated | same |
| Slot to slot | 44.5 across, 45.0 up, 63.3 direct | same |
| Underside | solder jumpers and through-hole pin stubs only | same |
| Box outside | 158 x 90 x 60 | vendor page |
| Box wall holes | six 13 mm, four with PG7 plugs, all on one long wall | vendor page and photos |

## Estimated

The box is too deep for calipers to reach the bosses squarely, so these are the
owner's eyeball numbers. The frame is built to be tuned from a fit check.

| Parameter | Now | Source |
|---|---|---|
| `boss_span` | 143 | 140 printed, its screws sat at the fork mouths (photo); +3, 1.5 a side |
| `boss_pitch` | 21.7 | 21 printed too tight, 22.5 a touch wide, 22 printed; 21.7 next |
| `end_ext` | 3 | owner; each end bar 3 mm longer (6 in all) |
| `slot_d` | 2.8 | M2.5 clearance for the six screws into the bosses |
| Boss height | 3.5 | owner; read as height, not hole diameter (agent's reading) |
| Solid post height | 2 | owner; lower than the bosses, so the frame passes over them |
| Inner floor | 151 x 83 | owner |
| Lid-screw column | round, in each corner; inner face ~11 from the outside wall square to it, ~11.5 on the diagonal from the outside corner; wall ~2.5. From the 158 x 90 outside: inner face at X ±68, Y ±34 | owner, calipers from outside |
| Floor to lowest gland nut | 2 to 3 | owner; the frame stays 14 mm clear of that wall in plan |
| `screw_d` | 3.7 | M3 clearance for the tier's standoff screws; guess |

## Design

- One plate, 148 x 77, lightened by a hex lattice: 9 mm cells, 2 mm walls, a
  2 mm rim. Cells are clipped where they meet a solid island (screw ends, rest
  pads, standoffs, rests, tier bosses, tie staples). 25.8 cm3 measured from the
  STL, against 11 for the earlier open frame; the plate is the stiffer of the two.
  `hex_flat`, `hex_web`, `rim_w` tune it.
- Each end bar has three fork slots, open toward the box wall, so a boss
  anywhere within `slot_reach` (outward) or `slot_reach + slot_in` (inward) of `boss_span` still takes its screw.
- Two standoffs, 6 mm, at the board's slot centres, each with an M3 heat-set
  insert. Two plain rests on the other diagonal so pushing a plug into a
  terminal block does not rock the board.
- Flat underneath, resting on the six bosses. Four pads reach over the no-hole posts, which sit
  about 1 mm lower; a 1 mm stick-on pad on each closes the gap if the plate rocks.
- Zip-tie strain relief: small staples, 5 x 8.4 mm and 4.5 mm tall, rounded on every edge but the foot, with a 0.8 mm chamfer at the foot of each leg,
  each with a low slot the tie passes under, all worked from above with the plate screwed in. Six along the gland-side edge,
  two on the left end beside the terminal blocks. The slot is 2 mm high under a flat roof, its top corners chamfered 0.5 mm, its mouths flared 0.5 mm
  so the tie bends over a curve. The roof's flat span, 3.4 mm between the chamfers, prints as a bridge
  between the legs, no support. Ties to 3.6 mm wide. The laser profile has no tie points: use stick-on tie mounts.
- `board_dy` moves the board, rails and standoffs together, away from the
  gland-nut wall.
- Display tier, a separate flat print (`part-tier-row.scad`), no supports: two TM1637s on 3 mm printed bosses and
  the SSD1306 on four 10 mm M2 F/F standoffs through plain 2.5 mm holes, in one column. It sits on three 25 mm M3 F/F standoffs in heat-set inserts in
  10 mm pads on the plate; three M3 from above hold it down.
- Four more insert pads (`mid_cols`) wait for a future middle tier.
- Light sensor, on the tier under the OLED: the LM393 module ([`parts.md`](../../parts.md)) in a cradle
  between the OLED's post rows, photocell end 4 mm out past the tier's left edge so the cell sees the lid.
  It sits on edge ledges clear of its solder, side walls stop it turning (the back one starts past the back-left tier screw head), and one M3 goes up from under the tier
  through its hole, a nut on the board top; a round recess in the tier's underside takes the screw head (a nut, not a heat-set insert: the hole is 3.7, the insert 4.0). Bend the header pins down.

## Assembly

`assembly.py` renders the parts in the box from `assembly.scad`. Boards are boxes; part heights,
are guesses.

![tier](out/assembly_tier.png)
![assembled](out/assembly.png)
![exploded](out/assembly_exploded.png)

Order, on the bench then in the box:

1. Tier: light sensor into its cradle, one M3 from under the tier and a nut on top; then the TM1637s onto their bosses, M2.5 up from under the tier, and the OLED.
2. Plate, out of the box: tier standoffs into the pad inserts, any time.
3. Plate into the box, six screws through the fork slots.
4. HALMET onto its standoffs, two screws from above.
5. Tier onto its standoffs, three screws from above. Then wire everything and fit the lid.

Two fixed steps: the tier covers the right-hand floor screws,
so the tier comes off before the plate. The standoffs come off only with the plate out of the box.
The tier overhangs the HALMET's right edge by 2 mm, so the HALMET comes off with the tier off; its left edge is 1.5 mm from the left floor-screw heads.

## Wiring

Pin numbers are from `HALMET.kicad_pcb` (hatlabs/HALMET-hardware) pad nets, read 2026-11-17.
GPIO picks avoid the strapping pins (5, 12, 15) and GPIO 33, which symphony-halmet drives as a test pulse. The hours display's DIO is on GPIO 14 (the JTAG TMS pin, header pin 19), which gives up hardware JTAG debugging; GPIO 13 (pin 17) stays free as an output.

| From | HALMET connector, pin | Net |
|---|---|---|
| Supply 0 V (N2K NET-C) | power/N2K 4-pin, 1 | GND |
| Supply +5 to 32 V (N2K NET-S) | power/N2K 4-pin, 2 | V+ |
| N2K CAN_H, CAN_L | power/N2K 4-pin, 3, 4 | empty off N2K |
| DS18B20 GND | 1-Wire 3-pin (not fitted from the factory), 1 | GND |
| DS18B20 VDD | 1-Wire, 2 | 3V3 |
| DS18B20 DQ | 1-Wire, 3 | GPIO 4, 2.2 k pull-up on the board |
| SSD1306 GND, VCC, SCL, SDA | I2C 4-pin socket, 1, 2, 3, 4 | GND, 3V3, GPIO 22, GPIO 21 |
| TM1637 VCC, both displays | GPIO 2x10, 1 | 3V3 |
| TM1637 GND, RPM display | GPIO 2x10, 3 | GND |
| TM1637 GND, hours display | GPIO 2x10, 16 | GND |
| TM1637 CLK, both displays | GPIO 2x10, 7 | GPIO 16 |
| TM1637 DIO, RPM display | GPIO 2x10, 5 | GPIO 17 |
| TM1637 DIO, hours display | GPIO 2x10, 19 | GPIO 14 |
| LM393 VCC | GPIO 2x10, 20 | 3V3 |
| LM393 GND | GPIO 2x10, 14 | GND |
| LM393 DO | GPIO 2x10, 11 | GPIO 35, input only, no internal pull-up |
| 10 k pull-up | GPIO 2x10, 11 to 20 | GPIO 35 to 3V3, so an unplugged module reads no flame |
| Piezo trigger, out to the engine-room pod | GPIO 2x10, 8, to X1 at the gland | GPIO 32 |

The 1-Wire header order is G, V, D; the one-wire bus board's terminals are G, D, V, so the cable between them crosses V and D.
The A and D input terminals sit on the isolated side (their own ground); none of these parts uses them.
The piezo alarm leaves this box for an engine-room pod: [`halmet-piezo-pod`](../halmet-piezo-pod/README.md#wiring).
Only GPIO 32 leaves; the FET, its resistors and the buzzer are in the pod, nothing for them in this box.

### Ribbon on J201, and the I2C plug

![ribbon and I2C wiring](out/ribbon-wiring.png)

Source: [`ribbon-wiring.drawio`](ribbon-wiring.drawio). The ribbon is 20-way rainbow, IDC on J201, its far end free (2026-12-16).
Every joint is a 2.54 mm Dupont crimp plug, no solder, so any module pulls out and swaps.

- **Pin 1 first.** The IDC's ▼ mark is pin 1; the map assumes brown is on it. Check: the second red wire (12) beeps to power/N2K pin 1 (GND). If it does not, the IDC is the other way round and every signal moves.
- **Colours repeat every 10.** The pins are picked so no module has two wires of one colour; among the wires in use only brown repeats, 1 (+3V3) and 11 (GPIO 35). Black (20) is +3V3, not ground. Flag each end with its pin number before it is crimped.
- **Two splits, in bought parts.** Pin 1 (+3V3) and pin 7 (CLK) each feed both TM1637s through a Dupont Y jumper, one in, two female out. The hours display takes its ground from pin 16, so ground needs no split.
- **Spares** (2, 4, 6, 9, 10, 12, 13, 15, 17, 18) are crimped and parked in one 2×5 housing, so no bare end touches anything: 13 and 15 are strapping pins, and IO12 pulled high at boot stops the board booting.
- **The 10 k pull-up on GPIO 35.** Most LM393 modules carry their own 10 k on DO, which holds the pin while the module is plugged in (agent's reading, not checked on this module): measure DO to VCC on the bare module. With the module unplugged, a dummy plug holds it: a 10 k with one lead crimped into each of two male contacts, in a 1×3 male housing on VCC and DO.
- **I2C**: J702 is a female 1×4 socket on the board (1 GND, 2 3V3, 3 SCL, 4 SDA). A 1×4 male plug goes in; a 4-wire splitter feeds a 1×4 female onto the OLED and a 1×4 female to the gland for an external I2C run. Read the OLED's pin order off its board; some put VCC before GND.

Bench list: 2.54 mm Dupont female crimp contacts for 28 AWG (and a few male, for the Y inputs and the dummy plug); housings: twelve 1-pin, one 1×3, one 2×5, one 1×4 male, two 1×4 female; two Dupont Y jumpers; the 4-wire I2C splitter; a Dupont crimper (SN-28B class); pin-number flags.

## Fit check

`out/halmet-enclosure-mount_gauge.3mf` is the same outline as a 1 mm plate with big windows;
2 mm stubs, holed through, mark the standoffs, rests and tier and mid-tier pads. Lay it on the bosses, read where
each boss sits in its fork, and change `boss_span` and `boss_pitch` to centre
them.

`out/halmet-enclosure-mount_tier-gauge.3mf` is two hollow, square-sided plates, one for the segment
display's holes and one for the OLED's (not the photocell). Every size is a parameter at the top of
`part-tier-gauge.scad` (Customizer): hole spacing, hole diameter, margin, thickness, rim. Plate size is
hole spacing + hole diameter + 2 x margin, so calipering it checks the print against the numbers.

## Laser

`out/halmet-enclosure-mount_scad.dxf` is the same outline with M3 through
holes where the standoffs go; use two loose 6 mm M3 spacers. 3 mm acrylic
cuts cleanly but cracks at a fork tine if a screw is overtightened; a printed
frame is the better part for a boat.
