# Gas sensor board

Related: [`reference/halmet_firmware.md`](https://github.com/mark-brannan/symphony/tree/main/reference/halmet_firmware.md)

Purpose: a small carrier for up to three heated gas sensors, for the engine space or anywhere else aboard, made at OSH Park.
**Nothing is drawn yet.** This is the design so far. What the parts are and what they can sense: [gas-sensors](../gas-sensors/).

## Asked for (owner, 2026-12-31)

- Start with MQ-2, MQ-7 and MQ-135. Look for an easily reused or adjusted way to take MP-4 and MP-7, or both kinds, along the way.
  This is a start, not a choice of family: "I don't have enough info now to know."
- Keep the PCB as small as possible.
- Modules need not lie in the board's plane. The ADS1115 might overlap the board on plain pin headers; the MQ sensors might rise
  perpendicular to it and face out through a printed enclosure they screw into.
- The I2C sensor (BME680/688/690) might go in a separate enclosure. Reusing the existing BME688 housing is undecided.

## Proposed: a carrier strip and plug-in sensor heads

Everything below is an agent's proposal, not yet agreed by the owner.

![proposed layout, and what to measure on a module](out/layout.png)

Drawn by `layout.py` from typical listing sizes, none measured.

- **Carrier:** three 1x4 sensor headers in a line, about 21 mm apart, so the modules stand side by side and all face one vented wall.
  The ADS1115 module lies flat over the board on its 1x10 header. About 53 x 15 mm, $6 for three (guess).
- **Sensor head:** a bought MQ module, or our own small board carrying one bare sensor on the same four pins. Changing sensor family
  means changing a head; the carrier stays as it is.

| Header pin | Bought module | Our head |
|---|---|---|
| 1 | VCC (5 V) | 5 V |
| 2 | GND | GND |
| 3 | DO, not used | heater switch line |
| 4 | AO | AO |

- Pin 3 reaches the host only through a solder jumper, open by default: a bought module can put 5 V on DO.
- The heater FET sits on our head, low side, on by default. The idle gate voltage must stay at 3.3 V or less, as the host sees it.
- Each AO meets 3.9 k over 6.2 k on the carrier, and the ADS1115 reads the tap: 3.07 V at most from 5 V. This is also the load
  resistor for a bare sensor. Channel 4 reads the 5 V supply through its own divider.
- 3.3 V, SDA and SCL come in by a Qwiic socket; a second socket passes them on to the BME688. 5 V comes in on a screw terminal
  from its own converter: about 0.45 A with all three heaters on (MQ-135 taken as equal to the MQ-2, a guess).
- The MQ-7 reads CO only with its heater cycled, 60 s at 5 V and 90 s at 1.5 V, so it needs our head and the switch line.
  A bought module's heater is always on.

## One head for both families

Both patterns share a centre and do not touch: MP pads reach about 3.0 mm out, MQ pads start about 3.7 mm out.

| | MQ (six pins) | MP-4 (four pins) |
|---|---|---|
| Pins | 9.5 mm circle at 0, 180, +/-45 and +/-135 degrees | 3.1 mm square |
| Hole | 1.27 | 1.2 |
| Heater | the pins at 0 and 180 | 1 and 2, the pair beside the case's tab |
| Sensing | one pair each side, each pair joined | 3 and 4 |
| Source | [Pololu 1479 drawing](https://www.pololu.com/file/0J1910/pololu-carrier-for-mq-gas-sensors-dimensions.pdf) | EasyEDA library, LCSC C242498 (footprint `SENSOR-TH_MP-5`) |

MP-7: Winsen lists the same 9.4 mm case diameter. Its pin drawing was not seen; Winsen's site refuses automated downloads of the
[manual](https://www.winsen-sensor.com/d/files/MP-7.pdf), so a person has to open it.

## Enclosure (proposed)

Its own box, not shared with the BME688: the heaters give off up to about 2.3 W and would skew its temperature and humidity.
The BME688 housing can stay as it is, joined by a Qwiic cable. The sensors screw to the vented wall and the carrier hangs from
them, so the box sets the header spacing. Settle the module's hole pattern before fixing the 21 mm.

Not for the propane locker: hot sensors and plain electronics are an ignition source there. Symphony's `halmet_firmware.md`
puts the MQ-2 at the locker drain; that line needs changing.

## To check on the parts in hand

| What | If it is wrong |
|---|---|
| Header order on the MQ-2 and MQ-135 modules, taken as VCC GND DO AO | 5 V lands on the wrong pin |
| Module width (20 mm on one listing), hole pattern, and whether its pins are straight or bent | header spacing, and whether the module stands up |
| ADS1115 module header, taken as VDD GND SCL SDA ADDR ALRT A0 A1 A2 A3 | new board |

## Building it

Board code to reuse: `to_kicad`, `up_socket` and `assembled` in [qwiic-header-board](../qwiic-header-board/model.py), the 5.08 mm screw
terminal in [midship-switch-channel](../midship-switch-channel/model.py), and `fab`, `route` and `fill` in `src/shop/pcbfab.py`.
`route` takes freerouting's jar, on this box at `~/.cache/freerouting/`.
