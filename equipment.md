# Equipment

What the shop has, at the detail a design needs. Not an inventory: rows a
project depends on get filled when that project needs them.

## Machines

| Machine | Model | Controller or software | Notes |
|---|---|---|---|
| 3D printer | Creality K2 Plus | OrcaSlicer | Hardened nozzle, swapped by job: usually 0.4 mm, sometimes larger; confirm per print. Preferred materials ABS and ASA, both currently giving trouble. Filament: plenty, not catalogued. Machine facts: `projects/k2-plus-mods/printer-notes.md`. Its size and shape: `projects/k2-plus-mods/dimensions/` |
| Laser | Omtech K40+ | LightBurn | Modified: tube about 6 to 8 in longer than stock, power supply now probably 50 or 60 W (owner's estimate, unmeasured). Bed size unmeasured |
| CNC router | Onefinity Foreman Pro | Buildbotics (the Onefinity BB controller), not Masso (owner, 2026-12-08) | CAM is hand-written g-code |

## CNC router

What hangs on the Onefinity. Sizes are listing values until measured. The machine's own sizes, from Onefinity's drawings and forum measurements: [onefinity-dimensions.md](onefinity-dimensions.md).

| Part | Model | Notes |
|---|---|---|
| Spindle | Huanyang, water cooled, 2.2 kW, 220 V, 400 Hz, 24,000 RPM | Ø80 mm body (listing). ER20 collets, ER20-M (M24) clamping nut |
| VFD | Huanyang HY series, 4 kW (5 HP), 220 V single phase in | Serial control from the BB. A Huanyang FC series 4 kW is also on hand, not in use |
| Braking resistor | 200 W, 200 Ω, aluminium housed | On the VFD |
| DC supply | Arcity HY-PJ073: +24 V, +12 V, +5 V (5 V 10 A, 12 V 12 A by the listing) | Wall-mounted beside the VFD (owner's photo, 2026-12-10). Feeds the LED ring, the laser cross hairs and the touchscreen's USB |
| LED ring | Qasim 90 mm halo ring, 12/24 V | The larger of two pairs bought; it fits outside the Ø80 spindle (owner, 2026-12-10, "fairly certain") |
| Spindle cable | 16 AWG 4-conductor shielded (UL2464) | VFD to spindle |
| Control cable | 22 AWG 2-conductor shielded (UL2464) | Probably the VFD's serial line (pencil) |
| Camera | Logitech C270, 720p | On the BB |
| Tram | SST mill tram, 1/4" shank | |
| Dust collection | Grizzly, 240 V, in a separate building | Being ducted through the wall; hooked up ad hoc for now |

Tooling, by shank and kind: 1/4" and 1/8" end mills (upcut, downcut,
single flute, 4-flute roughing), 90° V-bits, round-nose, roundover,
surfacing bits (1" and 2", one with inserts). 1/8" bits run in a 1/4" to
1/8" collet adapter.

## Computers

| Machine | Role | Software |
|---|---|---|
| Windows PC, WSL2 | Where the agent runs | VS Code, OpenSCAD (Windows install), uv/Python |
| Mac, in the workshop | Drives the machines (confirm) | LightBurn, OrcaSlicer (confirm) |

## Measuring

Several calipers, digital and dial. Calipers are the source of truth for
every dimension.
