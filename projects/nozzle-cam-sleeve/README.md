# nozzle-cam-sleeve

A sleeve that fills the half-round camera cradle of the Printables
[1268383](https://www.printables.com/model/1268383-k2-plus-nozzle-camera-mount) mount (no-Cartographer V2) and holds
the 5.5 mm USB endoscope on hand in a slip bore. Context: [small-mods.md, Nozzle camera](../k2-plus-mods/small-mods.md#nozzle-camera).

Everything here is a first guess, in pencil. No caliper reading of the printer or the mount exists (owner, 2026-12-04);
the owner will caliper the camera head.

| Number | Value | Source | A millimetre of error does |
|---|---|---|---|
| Camera head diameter | 5.4 | owner, calipered 2026-12-04, pen; the collar behind it is the same | bore 0.4 mm tight or sloppy: a reprint of a 5 g part |
| Camera head length | ~35 | owner, 2026-12-04 | 13 mm sticks out of the 22 mm sleeve; its threaded tip takes a 90° mirror or a wire guard |
| Sleeve outside | 15.8 | the mesh's cradle, ~16 at its middle, flaring to ~18 at the mouth | 0.5 over: sleeve won't seat, sand it; under: foam tape takes it up |
| Sleeve length | 22 | guess (the cradle's length was not recoverable from the mesh) | trim or add tape; nothing breaks |
| Bore axis | along the sleeve axis | keeps the author's aim; his tilt and nozzle distance were not recoverable | the one that matters: focus at 3-5 cm depends on it |

Fit: the head slips in the bore with 0.4 mm over its diameter, loose. The sleeve sits in the cradle on foam tape,
as the author's camera did; the gap to the cradle is whatever the tape takes up. Clamp surface: none, nothing is
screwed; the head is held by the bore and, if it creeps, a wrap of tape on the cable.

Print: stands on its end, no overhang, no support. PETG.

Gauge: `part-gauge.scad` prints three rings, bores 0.2, 0.4 and 0.6 mm over the head, 8 mm tall. The one the head
slips through freely without rattling sets `bore_clear`.

Open: whether the author's cradle aim puts the nozzle at 3-5 cm from the head. Seat the sleeve, look at the live
view, and adjust the model only if it is not sharp.
