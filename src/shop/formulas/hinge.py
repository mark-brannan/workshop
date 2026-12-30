"""A pin turning dry in a bearing: how far off the axis a load must pull before it turns.

Sources
  STATICS  D. Baker and W. Haynes, "Engineering Statics: Open and Interactive", section 9.1.6, "Journal Bearings"
           https://eng.libretexts.org/Bookshelves/Mechanical_Engineering/Engineering_Statics%3A_Open_and_Interactive_(Baker_and_Haynes)/09%3A_Friction/9.01%3A_Friction/9.1.06%3A_Journal_Bearings

Units: mm, angles in degrees.
"""

from __future__ import annotations

import math


def friction_circle(radius: float, friction: float, cone: float = 0.0) -> float:
    """Radius of the friction circle: a load whose line passes further than this from the axis turns the pin.

    r_f = r * sin(phi), tan(phi) = friction. Times the load, it is the moment friction can resist.
    Source: STATICS. Units: mm in and out.
    ASSUMPTION, not in the source: on a cone point, ``cone`` degrees from its axis to its side (0 is a plain pin), the
    sideways push on the slope raises the friction as a wedge does: tan(phi) = friction / cos(cone).
    Assumes: dry, touching along one line, at ``radius``; a cone's worst case is the widest radius that touches.
    Holds: 0 <= cone < 90. The figure for starting from rest is the higher one; use it for a part that must start.
    """
    return radius * math.sin(math.atan(friction / math.cos(math.radians(cone))))
