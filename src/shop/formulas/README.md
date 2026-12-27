# formulas

Published strength formulas for plastic parts, and the numbers they need.

Kept liftable: nothing here imports from the rest of `shop`, or from outside the standard library.

| Path | What |
|---|---|
| `snap.py` | cantilever snaps, fillets, push-in and pull-out, a cleat pulled apart |
| `section.py` | area, centroid, second moment of a cut |
| `screw.py` | thread strip-out in plastic |
| `hinge.py` | friction in a hinge that turns dry |
| `layers.py` | strength at an angle to the print layers |
| `materials.py` | reads `data/materials.json` |
| `data/materials.json` | ASA, ASA-CF, ABS as printed; every value with its source, all in pencil |
| `data/fixtures/*.json` | inputs and expected results from the sources, for any implementation to test against |

Units: millimetres, newtons, megapascals; strain as a fraction (0.02 is 2 %); angles in degrees.
