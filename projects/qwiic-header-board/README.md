# Qwiic header board and I2C tee

Related: [`reference/halmet_firmware.md`](https://github.com/mark-brannan/symphony/tree/main/reference/halmet_firmware.md)

Purpose: give the HALMET's I2C socket (J702), or any other 2.54 mm I2C header, a Qwiic / STEMMA QT port.
Four header holes, SDA SCL VCC GND, wired to one JST SH 4-pin socket. Board 10.16 x 8.62 mm.

**For the HALMET, use the tee board (next section).** The Qwiic boards are for other uses: their plugs hold by friction and their
sockets are surface mount.

## Tee board: the HALMET's I2C split

![both faces](out/tee/faces.png)

Splits J702 two ways: the OLED, and the panel connector to the I2C devices outside the box (ADS1115 and others). Board 10.16 x 6.51 mm,
two rows of four holes, SDA SCL VCC GND in both, joined straight across.

- Rear row: a long-pin 1 x 4 header, soldered to the board. It goes down into J702 and up through the board; the OLED's Dupont ribbon
  plugs on top. A stacking header, with a socket on top, also works if the ribbon has pins.
- Front row: four stranded wires soldered in, to the panel connector. The holes are 1.0 mm.
- SDA is on the left, as on the HALMET, with the wire row toward the near edge. **Turned round, it swaps SDA with GND.**
- Match the OLED by its labels: some modules swap VCC and GND.
- Hot glue holds it down (owner), over the wire joints and the first of the insulation, after the test. It softens with heat.

`tee.py` builds it into `out/tee/`. [Built, with stand-in parts](out/tee/assembled-front.png).

## One-port board

![built, with stand-in parts](out/assembled-front.png)

| Header pin | Signal | Qwiic socket pin | Qwiic wire |
|---|---|---|---|
| 1 (square pad) | SDA | 3 | blue |
| 2 | SCL | 4 | yellow |
| 3 | VCC | 2 | red |
| 4 | GND | 1 | black |

- The header order is the HALMET's: J702 reads SDA, SCL, 3V3, GND left to right from the top, in Hat Labs' `HALMET.kicad_pcb`.
  A male header soldered from below plugs straight in. **Reversed, it swaps power and ground:** match the printed SDA and GND to the HALMET's.
- VCC passes straight through: no regulator, no level shifter, no pull-ups. Qwiic boards expect 3.3 V.
- All copper is on top, no vias. SDA goes round under the socket's body, because the two connectors order SDA and SCL oppositely.
- No mounting hole: the header holds it.

## Two-port board

![both faces](out/two-port/faces.png)

Same header, a Qwiic socket on each face, 10.16 x 9.69 mm. It stands upright on a right-angle (L) header:

- Front: the port points up, away from the HALMET. Back: the port points toward the GND end, under the display tier.
- **The L header goes on the back**, the face that says "L PIN THIS SIDE". On the front it would turn the board round.
- Both ports are the same bus. The header holes join the two faces; no vias. The back socket's lower solder tab carries GND.
- Solder both sockets before the header.
- In the [HALMET's box](../halmet-enclosure-mount/): ~21 mm from the board's top to the lid, ~4 mm from the side plug to the
  display tier's underside. Pencil: a typical 8.5 mm socket and L header, not measured.

`two_port.py` builds it into `out/two-port/`. Pictures with stand-in parts: [front](out/two-port/assembled-front.png), [back](out/two-port/assembled-back.png).

## Parts

| Part | Note |
|---|---|
| JST SM04B-SRSS-TB, or Adafruit 4208 (pack of ten) | side entry, surface mount; solder it before the header |
| Tee board: 1 x 4 long-pin header, 2.54 mm | about 6 mm of pin below its plastic, 10 or more above, to pass the board and hold a Dupont plug |
| Qwiic boards: 1 x 4 male header, 2.54 mm | 0.64 mm square pins; holes are 1.0 mm. Straight for one port, right-angle for two |

## Order

Ordered: six tee boards ($1.00) and six two-port boards ($1.50), OSH Park order hCnpvTX2, paid 2026-12-30, to experiment with. Not yet in hand.
The one-port board is not ordered.

Upload the zip at https://oshpark.com/ .

| Board | Zip | Should report | Three | Six |
|---|---|---|---|---|
| Tee | [`i2c-tee-gerbers.zip`](out/tee/fab/i2c-tee-gerbers.zip) | 0.40 x 0.26 in | $0.51 | $1.03 |
| One port | [`qwiic-header-board-gerbers.zip`](out/fab/qwiic-header-board-gerbers.zip) | 0.40 x 0.34 in | $0.68 | $1.36 |
| Two ports | [`qwiic-two-port-gerbers.zip`](out/two-port/fab/qwiic-two-port-gerbers.zip) | 0.40 x 0.38 in | $0.76 | $1.53 |

$5 per square inch buys three, in lots of three. Arithmetic from that rate, not a site quote.
The rest of the order steps: [one-wire bus board](../one-wire-bus-board/oshpark.md#the-order).

`uv run python projects/qwiic-header-board/model.py`, and `two_port.py` and `tee.py` beside it, rebuild everything and stop on a rule violation.

## Not yet proven

The socket's land pattern is KiCad's for the JST part. None of the boards, nor the fit of a header in the HALMET, has been tried.
