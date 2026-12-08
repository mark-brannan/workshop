# Equipment

What the shop has, at the detail a design needs. Not an inventory: rows a
project depends on get filled when that project needs them.

## Machines

| Machine | Model | Controller or software | Notes |
|---|---|---|---|
| 3D printer | Creality K2 Plus | OrcaSlicer | Hardened nozzle, swapped by job: usually 0.4 mm, sometimes larger; confirm per print. Preferred materials ABS and ASA, both currently giving trouble. Filament: plenty, not catalogued. Machine facts: `projects/k2-plus-mods/printer-notes.md` |
| Laser | Omtech K40+ | LightBurn | Modified: tube about 6 to 8 in longer than stock, power supply now probably 50 or 60 W (owner's estimate, unmeasured). Bed size unmeasured |
| CNC router | Onefinity Foreman Pro | Buildbotics (the Onefinity BB controller), not Masso (owner, 2026-12-08) | CAM is hand-written g-code |

## Computers

| Machine | Role | Software |
|---|---|---|
| Windows PC, WSL2 | Where the agent runs | VS Code, OpenSCAD (Windows install), uv/Python |
| Mac, in the workshop | Drives the machines (confirm) | LightBurn, OrcaSlicer (confirm) |

## Measuring

Several calipers, digital and dial. Calipers are the source of truth for
every dimension.
