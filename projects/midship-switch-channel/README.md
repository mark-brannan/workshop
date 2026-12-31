# Midship switch channel

Related: [`diagrams/electrical/nav-light-controller.md`](https://github.com/mark-brannan/symphony/tree/main/diagrams/electrical/nav-light-controller.md), [`diagrams/electrical/midship-board.md`](https://github.com/mark-brannan/symphony/tree/main/diagrams/electrical/midship-board.md)

Purpose: try one channel of Symphony's midship board as a real PCB. An ESP32 pin turns a 12 V load on or off.
Every light, and the dry-bilge pump, uses this circuit. 31.2 x 49.2 mm, all through-hole.

![built, with stand-in parts](out/assembled-front.png)

![top](out/fab/top.png)

## Wires

| Terminal | Goes to |
|---|---|
| +12V, GND | the feed, through a fuse. **There is no fuse on the board** |
| OUT, GND | the load. In the boat, OUT goes by way of the channel's branch fuse |
| PIN, GND | the ESP32: any output pin that is not a strapping pin |

The transistor's metal tab is live: it sits at OUT. Keep a heatsink or a neighbouring tab off it.

## Parts

| Ref | Part | Note |
|---|---|---|
| Q1 | IRF4905, TO-220 | *stand-in.* 55 V, 0.02 ohm, 20 V gate. Pin 1 gate, 2 drain and tab, 3 source, as drawn in [Infineon's datasheet](https://www.infineon.com/dgdl/irf4905pbf.pdf?fileId=5546d462533600a4015355e32165197c) |
| U1 | PC817, DIP-4 | the line on the board marks the pin 1 and 4 end |
| R1, R2, R3, R4 | 100 k, 22 k, 220, 10 k | 1/4 W |
| D1 | 15 V zener, DO-35 or DO-41 with leads under 0.75 mm | band to the marked end |
| D8 | SB560 | only for a motor, such as the pump; leave it out for a light |
| J1, J2, J3 | 2-way 5.08 mm screw terminals | Phoenix MKDS 1.5 size; takes 16 AWG |

At the pump's 3.5 A, Q1 makes about 0.25 W cold (3.5 x 3.5 x 0.02): no heatsink. Power tracks are 3 mm, with 1.8 mm necks at Q1:
a 10 C rise at 3.5 A or more by the IPC-2221 formula.

## Order

Upload [`midship-switch-channel-gerbers.zip`](out/fab/midship-switch-channel-gerbers.zip) at https://oshpark.com/ .
It should report 1.23 x 1.94 in. $11.90 for three, arithmetic from $5 per square inch, not a site quote.

`uv run python projects/midship-switch-channel/model.py` rebuilds everything and stops on a rule violation.

## Not yet proven

KiCad's rule check is clean. The circuit has not been built in any form, and no part has been held against the board.

## Board B: the whole midship board

![whole board, with stand-in parts](out/whole-board/assembled-front.png)

Eight channels, the ESP32 in sockets, four INA226 current sensors, the bilge probe's parts, the 12 V to 5 V module and all the terminals.
99 x 99 mm, two layers, routed; KiCad's rule check is clean. **Not built, and several parts are stand-ins:** an order now is a prototype.

[Top](out/whole-board/fab/top.png) · [bottom](out/whole-board/fab/bottom.png)

### Stand-ins

| Part | Drawn as | If it's wrong |
|---|---|---|
| Buck module A3 | four pins, 14.5 x 8.8 mm apart | **new board, or wire it on.** Buy the module first |
| ESP32 board | 38 pins, Espressif's order | rows 25.4 or 22.86 mm both fit; another pin order means a new board |
| Fuse F1 | 1 A, clips 22.6 mm apart | bend the clips, or a new board |
| Q1 to Q8 | IRF4905 | any TO-220 P-channel with gate, drain, source in that order |
| D80 | SB560 | any 5 A, 60 V Schottky with leads under 1.6 mm |
| Bus-voltage resistors R80 to R83 | 10 k | volts read 1.2 % low (the chip's input is 830 k); correct it in firmware |
| Lights feed | copper for 5 A, all lights together | fuse the feed to match |

CH5 has no ESP32 pin yet. Its input is the lone hole above CH5's resistors.

### Bilge probe

Drawn from [the dry-bilge README](https://github.com/mark-brannan/symphony/blob/main/research/dry-bilge/README.md); its R1 to R4 and C1 to C3 are R91 to R94 and C91 to C93 here.
**The midship firmware (`42f8f13`) expects a different circuit.** On this board it would read a dry probe as wet and run the pump.

### Not on it, on purpose

- The branch fuses and the bypass fuses: the bypass must work when this board does not.
- The shunts for P1, P2 and P4. Their current never crosses the board.

### Putting it together

- The transistor tabs are live and as little as 1.3 mm apart. No shared heatsink.
- Fit one lower ESP32 socket, in the row that matches the board bought. The current sensors sit under the ESP32.
- Take the 12 V off before plugging in USB.
- The lower right corner is 37 mm from the nearest screw. Hold it up while tightening terminals.

### Order

At https://cart.jlcpcb.com/quote , upload [`midship-whole-board-gerbers.zip`](out/whole-board/fab/midship-whole-board-gerbers.zip).
To have the small parts fitted, turn on PCB assembly, top side, and add the [parts list](out/whole-board/fab/midship-whole-board-bom.csv) and [positions](out/whole-board/fab/midship-whole-board-positions.csv).
In the preview, check that pin 1 of each INA226 is at the white tick. Everything with leads is soldered by hand.

`uv run python projects/midship-switch-channel/whole_board.py` rebuilds it. After moving a part, add `--route <freerouting.jar>`
([freerouting](https://github.com/freerouting/freerouting) 2.6.0, needs Java).
