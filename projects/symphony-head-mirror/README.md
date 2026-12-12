# symphony-head-mirror

Outline of the head's mirror over the sink, for a shatterproof replacement
(acrylic mirror, polycarbonate mirror or laminated glass). No corner is square.

## Deliverables

- `out/symphony-head-mirror.dxf`: outline in mm on layer `cut`, front view (reflective face up).
- `out/symphony-head-mirror.png`: dimensioned drawing, front view.

The shape is not symmetric: a piece cut mirror-imaged will not fit. Cut it
reflective face up, in the front view.

## Measured (2026-11-22, out of the boat, from the back)

Tape and speed square. Photos are in the owner's Downloads, `Symphony Mirror Photos`.

| Edge / corner | Reading | Photo |
|---|---|---|
| Long edge with "AGM 2 21-03" on the back (`top`) | 20 3/16 in | `..._083552` |
| Other long edge (`bottom`) | 20 1/16 in | `..._083518` |
| End with the two touching pads (`wide`) | 10 5/8 in | `..._083615`, `..._083626` |
| Other end (`narrow`) | 9 13/16 to 9 15/16, taken as 9 7/8 in | `..._083653`, `..._083809` |
| Across the middle | 10 1/4 in (check: the solved shape gives 10.25) | `..._083445` |
| Corner angles | speed square reads 85° | `..._083948`, `..._084015`, `..._084046` |
| Short diagonal, wide-top to narrow-bottom (2026-12-12, aboard) | 21 5/16 in | |
| Long diagonal, narrow-top to wide-bottom (2026-12-12, aboard) | "almost exactly 2ft" | |

Four sides plus one diagonal fix a four-sided shape. The outline is solved
from the short diagonal, a reading in sixteenths; the long one checks it. The
solve gives a long diagonal of 23.78 in (604 mm), 5.5 mm under 2 ft, which
agrees with "almost exactly 2ft". It puts the narrow-top corner at 82.7°, so
the speed square's 85° was off and the photo estimate was close:

| Corner | Photo estimate | Speed square solve (2026-11-22) | Diagonal solve |
|---|---|---|---|
| narrow-top | 82.8° | 85.0° | 82.7° |
| wide-top | 94.5° | 93.9° | 96.0° |
| wide-bottom | 84.2° | 83.9° | 81.8° |
| narrow-bottom | 98.5° | 97.2° | 99.5° |

Not measured: the thickness.

`Params.clearance_mm` takes an equal amount off every edge if the replacement
should be cut undersize.
