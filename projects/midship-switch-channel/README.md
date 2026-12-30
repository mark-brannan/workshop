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
| Q1 | IRF4905, TO-220 | *stand-in.* 55 V, 0.02 ohm, 20 V gate. Pins G D S by memory of the package: check against the datasheet |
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

## The whole board, as an example

![whole board, placed](out/whole-example/assembled-front.png)

Eight channels, the ESP32 in sockets, four INA226 current sensors, the 12 V to 5 V buck module and all the terminals fit on 99 x 99 mm.
Placed only: no tracks, 167 connections to route. It cannot be ordered. `whole_board.py` builds it.

| | |
|---|---|
| OSH Park | about $76 for three |
| ESP32 socket | 38 pins, rows 25.4 apart: a guess, makers differ |
| Missing | the bilge probe's parts, the sensors' small parts, bus pull-ups |
| Not on it, on purpose | the branch fuses and the bypass fuses. The bypass must work when this board does not |
