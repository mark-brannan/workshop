# Qwiic header board

Related: [`reference/halmet_firmware.md`](https://github.com/mark-brannan/symphony/tree/main/reference/halmet_firmware.md)

Purpose: give the HALMET's I2C socket (J702), or any other 2.54 mm I2C header, a Qwiic / STEMMA QT port.
Four header holes, SDA SCL VCC GND, wired to one JST SH 4-pin socket. Board 10.16 x 8.62 mm.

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

## Parts

| Part | Note |
|---|---|
| JST SM04B-SRSS-TB, or Adafruit 4208 (pack of ten) | side entry, surface mount; solder it before the header |
| 1 x 4 male header, 2.54 mm | 0.64 mm square pins; holes are 1.0 mm |

## Order

Upload [`out/fab/qwiic-header-board-gerbers.zip`](out/fab/qwiic-header-board-gerbers.zip) at https://oshpark.com/ . It should report 0.40 x 0.34 in.
Three boards $0.68, six $1.36: $5 per square inch buys three, in lots of three. Arithmetic from that rate, not a site quote.
The rest of the order steps: [one-wire bus board](../one-wire-bus-board/oshpark.md#the-order).

`uv run python projects/qwiic-header-board/model.py` rebuilds everything and stops on a rule violation.

## Not yet proven

The socket's land pattern is KiCad's for the JST part. Neither the board nor the fit of its header in the HALMET has been tried.
