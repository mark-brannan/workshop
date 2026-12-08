# K2 Plus rear feed (render only)

Purpose: see the back of the K2 Plus with the CFS buffer in
[the side mount](../k2-clip-in-filament-buffer-side-mount/README.md) tilted 45°, fed from a CFS on top, and
[the Y](../k2-plus-y/README.md) 10 mm before the push-fit union on the tube into the chamber. Nothing here
prints; `assembly.py` draws it.

- The buffer is tilted 45° and moved in and down (owner's idea, 2026-12-08): top end up and outboard, inlet low and inboard.
- Tilted, the mount's two holes no longer sit on the bracket's two screws, drawn in yellow: it needs new holes or an adapter.
- The CFS tube comes over the back edge at x 230, clear of the slot and the chute, drops, and loops up into the buffer.
- Tightest bends (computed): buffer to the Y 89; CFS to buffer 70 in the loop, 66 over the edge. Upright, buffer to Y was 55.
- The loop's low point is at z 316, across the outboard fan grille, 15 off it.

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
| Where the buffer ships | lying flat, x 182–302, z ≈ 455 (in the 3D view, unticked) | the figure | drawing |

## Guessed or inferred

- The union's distance off the panel (12) and its size (Ø9.5 × 25).
- The buffer's ports: one at each end, CFS in at the bottom, out at the top. Creality's buffer has four inputs at one
  end and one output at the other; which end is down depends on how it clips in.
- The Y lies along the panel's top edge, flat face to the panel, outlet toward the union, curved leg down to the
  buffer; its inlet fittings end about 33 from the printer's side.
- The CFS on top: 380 × 290 × 250, centred, its outlet 60 up its back face at x 230.
- The tube from the spool on its wall beam is drawn cut short; its real run is unknown here.
- PC4-M10 fittings drawn as 12 hex × 8.
