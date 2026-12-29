# Masthead sky sensor

Related: [`diagrams/electrical/nav-light-controller.md`](https://github.com/mark-brannan/symphony/tree/main/diagrams/electrical/nav-light-controller.md)

Purpose: one small head at the masthead that logs daylight, its colour, UV and cloud cover (sky infrared temperature)
to Signal K. One custom board, assembled by JLCPCB, under one PTFE disc; the cat5 run down the mast plugs into it.
Supersedes the lower placements in [lux-capsule](../lux-capsule/README.md) and its siblings: the masthead is the only spot
with nothing above it (placement worked through 2026-11-20 against the Hans Christian 38T sail plan).

The schematic is drawn and passes KiCad's electrical rule check. Next: the board layout.

![Schematic](out/masthead-sky-sensor.png)

`shop build projects/masthead-sky-sensor` rewrites everything under `out/` from [`model.py`](model.py), the net list and picture only where the box has KiCad and pdftoppm; open
`out/masthead-sky-sensor.kicad_pro` in KiCad 9 to look round. An edit made in KiCad is lost at the next build: change `model.py`.
[`out/nets.csv`](out/nets.csv) lists every net and its pins, as KiCad reads them.

## How it is wired

| Bus | Who is on it | Why |
|---|---|---|
| Cable, 12 V | P82B96, 2.2 kΩ pull-ups, ESD diodes | Tx and Rx joined, so data and clock take one wire each |
| 3.3 V | P82B96, AS7331, MLX90632, 4.7 kΩ pull-ups | Both sensors read up to 0.96 V as low |
| 1.8 V | VEML7700, AS7341, behind a TCA9509 | They need a lower low than the P82B96 gives |

**The low that isn't low enough.** The P82B96 marks its own lows by never pulling below about 0.7 V on the sensor side.
The VEML7700 reads a low only under 0.4 V and the AS7341 under 0.54 V, so neither is sure to hear anything from it directly.
The PCA9306 first picked passes that 0.7 V straight through. The TCA9509 takes it as a low and drives its own, 0.3 V at most.

Worst case from the datasheets, in volts, from −20 to 60 °C:

| A low, sent by | to | Sent | Must be under | Margin |
|---|---|---|---|---|
| P82B96, at −20 °C (interpolated) | AS7331, MLX90632, TCA9509 | 0.90 | 0.96 | 0.06 |
| AS7331 or MLX90632 | P82B96, at 60 °C | 0.40 | 0.53 | 0.13 |
| TCA9509 | P82B96, at 60 °C | 0.20 | 0.53 | 0.33 |
| TCA9509 | VEML7700 | 0.30 | 0.40 | 0.10 |
| TCA9509 | AS7341 | 0.30 | 0.54 | 0.24 |
| AS7341, 0.4 V at 6 mA scaled to 1 mA | TCA9509 | 0.07 | 0.11 | 0.04 |
| VEML7700, estimated from its 3 mA rating | TCA9509 | 0.13 | 0.11, typically 0.15 | none guaranteed |

The last row is the one to try on the first board: read the VEML7700 cold and hot.

Highs have room. The 1.8 V side rises to its rail, 1.76 V at the regulator's 2 % low end at 25 °C (its temperature drift,
typically 100 ppm/°C, takes under 10 mV more); the VEML7700 needs 1.3 V and the AS7341 and TCA9509 need 1.26 V. The 1.7 V in
the chip table is the VEML7700's lowest advised pull-up supply, not its input level.

**Cable connector**, a 6-way pluggable screw terminal (KF2EDGR-3.5-6P; its plug is the 3.5 mm 6-way 15EDGK). Each cat5 pair takes two ways:

| Way | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| Signal | +12 V | GND | SDA | GND | SCL | GND |

The fourth pair doubles ways 1 and 2. What the cabin end must send:

- A regulated 12 V, not the battery: the P82B96 is rated to 15 V, 18 V at the very most. The SMAJ15A is for short spikes,
  and lets up to 24 V past at its full rated surge.
- Its own pull-ups to 12 V, 680 Ω or more. The two ends together may draw 30 mA a line, and this end takes 5.5 mA.

The head draws about 10 mA (estimated), so the 3.3 V regulator gives off about 0.1 W: the layout keeps it away from the MLX90632.

## Owner's calls, 2026-11-20

- Masthead.
- Four sensors on one board: lux, colour, UV, sky IR.
- The long-cable I2C extender is on the board, not a separate box.
- The mast cable is its own run with a P82B96 at each end, not a leg of the existing QwiicBus (PCA9615) bus.

## Constraints

- The masthead already carries the combination nav-light fixture. An anchor light ~0.2 m away puts roughly 5 lux on an
  upward diffuser (estimate) against ~0.001 lux of night sky: the head sits above the fixture or behind a shade ring.
- Window: lux, colour and UV under one PTFE disc (PTFE passes UV; glass does not). Sky IR looks through its own hole,
  open or under thin polyethylene film; glass, acrylic and PTFE block long-wave IR.
- Head printed in ASA. No coating or potting over the sensor faces (it yellows and biases colour and lux).
- Heel tilts the cosine response; imu-tray's tilt can correct it in software.
- Field cable meets the board by connector, never soldered.

## Chip check, 2026-11-19 (LCSC and JLCPCB stock lookups, datasheets)

| Role | Part | LCSC | Stock | $ @10 | Supply; I2C | Addr |
|---|---|---|---|---|---|---|
| Lux | VEML7700-TT | C1850416 | 5900 | 0.99 | 2.5–3.6 V; bus 1.7–3.6 V | 0x10 |
| Colour | AS7341-DLGM (OLGA-8) | C2649486 | 5237 | 6.45 | **1.7–2.0 V**; pins abs max 3.6 V | 0x39 |
| 1.8 V rail for AS7341 | XC6206P182MR | C21659 | 31374 | 0.16 | — | — |
| Sky IR | MLX90632SLD-DCB-000-RE | C7541116 | 2425 | 6.18 | 3.0–3.6 V, 3.3 V I2C; 50° FOV | 0x3A / 0x3B |
| UV | AS7331-AQFM (OLGA-16), UVA/UVB/UVC | C20482877 | **0 at JLC** | 13.09 | 2.7–3.6 V; needs a 3.3 MΩ ±1 % REXT | 0x74–0x77 by A0/A1 |
| Long cable | P82B96DGKR (MSOP-8), one at each end | C2652360 | 982 | 2.67 | 2–15 V; cable side at 12 V; 400 kHz over at least 20 m | — |

All JLC "extended" parts. No address clashes.

Added with the schematic (JLC stock 2026-12-28, by the jlcsearch.tscircuit.com mirror):

| Role | Part | LCSC | Stock | $ |
|---|---|---|---|---|
| Low restorer and 1.8 V shift | TCA9509DGKR | C478462 | 30383 | 0.85 |
| 3.3 V from the cable's 12 V | HT7533-1 | C14289 | 256928 | 0.16 |
| Cable connector | KF2EDGR-3.5-6P | C441175 | 5111 | 0.16 |
| Cable ESD diodes | PESD15VL2BT | C38838 | 79731 | 0.15 |
| 12 V clamp | SMAJ15A | C113958 | 79986 | 0.04 |
| Reverse polarity | SS14 | C2480 | 2468258 | 0.02 |

The same day P82B96DGKR showed 2028, VEML7700-TT 2476, AS7341-DLGM 4882 and MLX90632 453. Resistors and capacitors carry their LCSC
number in the schematic.

Replaced (JLC stock lookup, TI and ams datasheets):

| Part | Why it went |
|---|---|
| LTR-390UV-01 | JLC: "no longer manufactured", 0 in stock |
| PCA9615 | 0 at JLC in both packages |
| PCA9306 | Passes the P82B96's 0.7 V low through; the AS7341 needs 0.54 V (2026-12-28) |

UV has no in-stock replacement at JLC: AS7331, LTR-390, VEML6075, SI1133, SI1145 and the GUVA photodiodes all show 0.
AS7331 is not marked end of life; it is picked on merit (true UVA, UVB, UVC channels, 3.3 V native).

## Open

- AS7331 sourcing: LCSC still shows 0 (2026-12-28). Search results showed Digi-Key with 2,372 and Farnell with 228, date of those counts
  unknown. So JLC global sourcing or a consigned part; read the live count before ordering.
- AS7331 reference resistor: its datasheet asks for 50 ppm/K. The 3.3 MΩ in JLC's stock is 100 ppm/K, up to 0.4 % on UV over 40 °C.
- Footprints for VEML7700, AS7331 and MLX90632: KiCad ships none, so they are drawn with the layout.
- Light through the PTFE disc: measure it beside a phone lux reading, and check the VEML7700 stays under saturation in sun.
- The cabin-end P82B96 board, where the mast run meets the Pi's I2C: not drawn, no project yet.
- MLX90632 calibration starts at −20 °C object; a clear night sky often reads colder.
- Whether JLC assembles the AS7341's OLGA package: unverified.
- Masthead geometry (fixture, antenna, wind instrument positions): not known; give the head room, no caliper trip.
