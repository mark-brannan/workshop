"""Strength of a layered print pulled at an angle to its layers.

Sources
  HANKINSON  "Hankinson's equation", Wikipedia (after R. L. Hankinson, 1921), https://en.wikipedia.org/wiki/Hankinson%27s_equation
  HERNANDEZ  R. Hernandez et al., "Analyzing the Tensile, Compressive, and Flexural Properties of 3D Printed ABS P430
             Plastic Based on Printing Orientation", Solid Freeform Fabrication Symposium, 2016, Table 2
             https://utw10945.utweb.utexas.edu/sites/default/files/2016/076-Hernandez.pdf
"""

from __future__ import annotations

import math


def at_angle(along: float, across: float, angle_from_z: float) -> float:
    """A strength (or a strain limit) for a pull ``angle_from_z`` degrees off print Z.

    s = along * across / (along * cos^2 + across * sin^2): 0 gives ``across``, 90 gives ``along``.
    Source: HANKINSON, for wood at an angle to its grain. Units: whatever ``along`` and ``across`` share.
    ASSUMPTION, not in the source: a print's layers behave as a wood's grain does.
    Holds: unproven for prints, and likely to flatter a slanted one: HERNANDEZ found printed ABS at 45 degrees no
    stronger in bending (59.5 MPa) than upright (59.8), against 122 lying flat. Read it as the hopeful end of a range
    whose cautious end is ``across``.
    """
    c = math.cos(math.radians(angle_from_z)) ** 2
    return along * across / (along * c + across * (1 - c))
