# K40 kerf and focus card

![the two test files](out/k40_kerf_focus.png)

Files: [`out/k40_focus.dxf`](out/k40_focus.dxf), [`out/k40_kerf.dxf`](out/k40_kerf.dxf). Kerf is the width the beam
removes. Never cut PVC or vinyl. Check the water is flowing, and stay with the machine.

**Import check.** After import, red `cut` is on LightBurn layer 02: yes / no. Blue `score` on layer 01: yes / no.
The bottom strip measures 100 mm wide in LightBurn: yes / no.

## 1. Focus (do first, on each material)

1. Lay a 160 x 25 mm offcut flat at one end, the other end raised 16 mm: each mark is then 1 mm higher than the last.
   Put the middle of the strip at the height you believe is in focus.
2. Set layer 01 to a faint score. Press **Frame** (laser off) and watch that the head clears the raised end.
3. Run it. The thinnest, sharpest line wins. Measure from a fixed point on the head down to the strip at that line.

## 2. Kerf and fit (at that focus)

1. Layer 01: the faint score. Layer 02: power and speed that just cut through. In **Preview**, check that each
   outline is cut after what is inside it.
2. Push the ten squares to one end of the hole they came from. **H** = length of the hole. **L** = length of the ten
   squares together. **Kerf = (H - L) / 11.** LightBurn's kerf offset is half of that.
3. Push one square, edge first, into the comb's slots: **S** = the first slot that takes it and holds it.

| Slot | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|
| Drawn width, mm | 2.5 | 2.6 | 2.7 | 2.8 | 2.9 | 3.0 | 3.1 |

## Readings

| | 3 mm ply | 3 mm acrylic |
|---|---|---|
| Date | | |
| Sheet thickness, calipers | | |
| Focus: winning mark (0 to 14) | | |
| Focus: head to surface there, mm | | |
| Score: power, speed | | |
| Cut: power, speed, passes | | |
| H, mm | | |
| L, mm | | |
| Kerf = (H - L) / 11, mm | | |
| S: slot number | | |
