# K2 Plus rear feed (render only)

Purpose: see the whole back of the K2 Plus as it will be fitted: the CFS buffer upright in
[the side mount](../k2-clip-in-filament-buffer-side-mount/README.md) with its holes behind the buffer, the
[exhaust shell](../k2-rear-exhaust/README.md) with its two outlet brackets and the risers going up from them, a spool
on the old holder screwed to a beam beside the printer, turned 90° (owner, 2026-12-11), feeding [the Y](../k2-plus-y/README.md), and a CFS on top with its tube and its
RS-485 cable. Nothing here prints; `assembly.py` draws it.

Redrawn 2026-12-11 (agent). The 45° buffer of 2026-12-08 is gone from the drawing; git history holds it.

- The buffer stands upright left of the exhaust shell: the mount's outboard column of holes, rows 3 and 4, on the bracket's two screws (owner, 2026-12-11). It hangs about 19 over the corner post (x 4.5 to 39.5; the panel starts at x 23); whether the plate sits flat there is unknown.
- The left riser runs straight through the Y and the push-fit union, as drawn. Riser and slot positions are both pencil.
- The CFS tube comes over the back edge at x 230, between the risers, drops 40 off the panel past the shell, and loops up into the buffer.
- Two 485 cables (manual p. 11): the long one from the CFS to the printer's port, dropping at x 82; the short one from the CFS to the buffer's socket. The socket's place on the buffer is guessed.
- Tightest bends (computed): buffer to the Y 49 (27 where it hung first); CFS over the edge 86, in the loop 78; spool to the Y 42. The Y cannot go further inboard: the slot sends the tube out sideways and the union hangs on it (owner, 2026-12-11). Moving the buffer is what opens the bend: one row lower 35; on the mount's other hole column, 30 outboard over the corner post, 42; both, 49. Feeding the buffer into the Y's straight leg gives 19.

![rear feed](out/rear-feed.png)

## Where the numbers come from

Seen from behind: x from the printer's outer side on the left (its right side seen from the front), z from the feet.

| What | Value | Source | Kind |
|---|---|---|---|
| Printer | 495 × 515 × 640 | [Creality wiki, size figure](https://wiki.creality.com/products/fully-enclosed/k2plus/k2plus%E8%8B%B1%E6%96%87%E8%AF%B4%E6%98%8E%E4%B9%A6/1.4_equipment_size.png) | published |
| Back panel, grilles, chute, power | panel x 23–472, z 36–612; three Ø90 grilles at x 142.5 / 247.5 / 352.5, z 329; chute 46 × 42 at z 371–413; power at x 429, z 111 | [Creality combo wiring figure](https://wiki.creality.com/products/fully-enclosed/k2plus/k2plus%E8%8B%B1%E6%96%87%E8%AF%B4%E6%98%8E%E4%B9%A6/2.4.png), scaled to 495 × 640 and checked against 1503481's mesh (within 2 mm on four spacings) | drawing, ±5–10 |
| Tube into the chamber | a rubber slot on the panel's top edge at x ≈ 200, z ≈ 612; the push-fit union hangs loose on the tube at x ≈ 158–183 | same figure; [wiki, Replace PTFE tube](https://wiki.creality.com/en/k2-flagship-series/k2-plus/replace-ptfe-tube) | drawing and photo |
| Spool bracket screws | 30 apart, one above the other, x ≈ 37, z ≈ 384 and 414 | spacing: the mount's mesh; place: the figure and [unbox photo](https://wiki.creality.com/en/k2-flagship-series/k2-plus/unbox-guide) | mesh; place ±10 |
| Buffer | 35 × 25 × 114 box, one push-fit each end | the mount's clips: 35 inside, catch 25 up, 114 between end walls | mesh |
| RS-485 port | x 92.5, z 96 | [dimensions](../k2-plus-mods/dimensions/README.md), photo | ±5 |
| Where the buffer ships | lying flat, x 182–302, z ≈ 455 (in the 3D view, unticked) | the figure | drawing |

## Guessed or inferred

- The union's distance off the panel (12) and its size (Ø9.5 × 25).
- The buffer's ports: one at each end, CFS in at the bottom, out at the top. Creality's buffer has four inputs at one
  end and one output at the other; which end is down depends on how it clips in.
- The Y lies along the panel's top edge, flat face to the panel, outlet toward the union, curved leg down to the
  buffer; its inlet fittings end about 33 from the printer's side.
- The CFS on top: 380 × 290 × 250, centred, its outlet 60 up its back face at x 230; its 485 cable leaves its back at x 122.
- The beam: 40 × 90, 240 to 280 out from the printer's side. The spool: 200 across, 70 wide, its spindle pointing back, centre 150 out from the side, z 430.
- The risers: 67 × 52 sleeves, 30 down over each outlet, straight up to z 700, then a 100 mm Y and the 4 in duct. Their real path is the owner's and unmeasured here.
- PC4-M10 fittings drawn as 12 hex × 8.
