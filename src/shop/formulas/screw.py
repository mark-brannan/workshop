"""A screw in plastic: the pull that strips its thread out.

Sources
  DUPONT  "General Design Principles for DuPont Engineering Polymers" (Module I, H-76838), E.I. du Pont de Nemours, 2000
          https://www.emcoplastics.com/assets/pdf/acetal/General%20Design%20Principles%20for%20Engineering%20Polymers.pdf
  TICONA  "Designing With Plastic: The Fundamentals" (TDM-1), Ticona, 2009
          https://res.cloudinary.com/engineering-com/image/upload/v1639229518/tips/Designing_With_Plastics_-_Ticona_Brochure_vghwzt.pdf

A heat-set insert's pull-out is not here: no source opened gave a relation, only test results.
"""

from __future__ import annotations

import math


def strip_out_force(pitch_diameter: float, engagement: float, tensile_yield: float) -> float:
    """Pull that shears the plastic thread off: F = (St / sqrt 3) * pi * Dp * L.

    Source: DUPONT p. 68, "Pull-Out Force". Units: mm, MPa in; N out.
    Assumes: the whole cylinder at the pitch diameter shears at once, a boss stout enough not to split (the guide asks
    for 2.5 screw diameters). Holds: engagement up to about 2.5 pitch diameters, past which stripping torque levels off
    (p. 67). For a screw driven along print Z the thread shears across the layers' edges, not between them; for one
    driven along a layer, use the strength across the layers.
    TICONA takes half this area: see ``strip_out_force_half``. The two bracket the answer.
    """
    return tensile_yield / math.sqrt(3) * math.pi * pitch_diameter * engagement


def strip_out_force_half(diameter: float, engagement: float, shear_strength: float) -> float:
    """The same pull by the cautious reading: F = shear * pi * d * L / 2.

    Source: TICONA p. 50, "The shear area of the threads, A, is approximately one-half the thread engagement cylinder",
    d the nominal thread diameter. Units: mm, MPa in; N out. Assumes: a full thread. Holds: no range given.
    """
    return shear_strength * math.pi * diameter * engagement / 2
