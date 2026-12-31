# HALMET display board

Related: [`reference/halmet_firmware.md`](https://github.com/mark-brannan/symphony/tree/main/reference/halmet_firmware.md)

Purpose: do the splitting inside the [HALMET's box](../halmet-enclosure-mount/) on one board instead of in crimps and splices.
It solders across the pins of both TM1637 displays, takes six wires of the ribbon, and gives the flame sensor's three wires out twice:
to the module in the case, and to the bus of [pods](../photocell-flame-pod/) outside it. 34.2 x 9.5 mm.

![both faces](out/faces.png)

![built, with stand-in parts](out/assembled-front.png)

## Holes

Left to right, from the box's right-hand wall ("THIS SIDE TO WALL"). The glands are to the left, the OLED to the right.

| Row | Left | Middle | Right |
|---|---|---|---|
| Top, display pins | GND VCC DIO CLK, display by the glands | 10 k, VCC to DO | GND VCC DIO CLK, display by the OLED |
| Middle, wires | GND DO VCC, flame sensors | ribbon, holes printed 1, 3, 5, 7, 11, 19 | GND DO VCC, flame sensors |
| Bottom, bare holes | insulation passes through, 1.8 | 1.2 | 1.8 |

| Hole printed | Ribbon wire | Colour | Net |
|---|---|---|---|
| 1 | 1 | brown | VCC (3V3) |
| 3 | 3 | orange | GND |
| 5 | 5 | green | DIO, display by the glands (RPM) |
| 7 | 7 | purple | CLK, both |
| **11** | **6** | blue | DO, every flame sensor |
| **19** | **8** | gray | DIO, display by the OLED (hours) |

- **The last two printed numbers are out of date:** the boards were ordered before the ribbon was moved onto wires 1 to 9. Wire 6 crosses over wire 7. The names on the display side are right.
- Wires 2 and 4 are not used: trim them short, staggered.
- **Both flame sets are the same three nets.** Left is nearer the glands, for the cable out; right is nearer the module under the OLED.
- **The bus:** the cable out runs G, D, V to a [one-wire bus board](../one-wire-bus-board/) of its own, and the pods star from that. Any sensor that sees light pulls DO low.
- **10 k:** holds DO high if every module is unplugged. Leave it out if one is always connected; each module has its own (agent's reading, not checked).
- RPM and hours the wrong way round: swap wires 5 and 8.

## Build

1. The displays read CLK, DIO, VCC, GND from the top, digits upright, pins on the right. A replacement display with any other order does not fit this board.
2. Screw both displays to the tier, pins straight out. Slide the board on, "DISPLAY SIDE" to the displays, and solder the eight pins.
3. 10 k from the wall side.
4. Each wire: in through its bare hole from the wall side, up behind the board, into the pad above it, soldered on the wall side.

The two displays are then one unit; to part them, unsolder four pins.

## Fit

| Value | mm | Source |
|---|---|---|
| Display pin order, both | CLK DIO VCC GND from the top | owner, read off the displays, 2026-12-30 |
| Display to display | 24.0 | `tm_y`, `part-tier-row.scad` |
| Pins past the display's edge; above its back | 6.8; 5 | owner, caliper ([`parts.md`](../../parts.md)) |
| Pin holes | 1.1 | 0.64 square pins; the rest is room for the displays' screws |
| Pin ends to the box wall | ~1.9 | from the owner's 151 inner floor length; the lid's inside is not measured; clip the tips if they touch |
| Board's bottom edge over the tier's top | ~0.5 | arithmetic |
| Ribbon insulation | ~0.9 | guess, 28 AWG |
| Sensor wires' insulation | up to 1.7 | guess |

An error of a millimetre in any of these costs nothing but the first: the displays' spacing must be within about 0.4, and their screws have play.

## Order

Ordered: six boards, OSH Park order hCnpvTX2, paid 2026-12-30, $5.00, to experiment with. Not yet in hand.

Upload [`halmet-display-board-gerbers.zip`](out/fab/halmet-display-board-gerbers.zip) at https://oshpark.com/ . It should report 1.35 x 0.37 in.
$2.52 for three, arithmetic from $5 per square inch, not a site quote. The rest of the steps: [one-wire bus board](../one-wire-bus-board/oshpark.md#the-order).

`uv run python projects/halmet-display-board/model.py` rebuilds everything and stops on a rule violation.

## Not yet proven

KiCad's rule check is clean. No board has been tried on the displays.
