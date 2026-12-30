"""A screw or a heat-set insert in plastic: the pull that strips it out, and the pull that takes its boss with it.

Sources
  DUPONT  "General Design Principles for DuPont Engineering Polymers" (Module I, H-76838), E.I. du Pont de Nemours, 2000
          https://www.emcoplastics.com/assets/pdf/acetal/General%20Design%20Principles%20for%20Engineering%20Polymers.pdf
  TICONA  "Designing With Plastic: The Fundamentals" (TDM-1), Ticona, 2009
          https://res.cloudinary.com/engineering-com/image/upload/v1639229518/tips/Designing_With_Plastics_-_Ticona_Brochure_vghwzt.pdf
  CNCK    S. Hermann, "Helicoils, Threaded Insets and Embedded Nuts in 3D Prints", CNC Kitchen
          https://www.cnckitchen.com/blog/helicoils-threaded-insets-and-embedded-nuts-in-3d-prints-strength-amp-strength-assessment
  SPIROL  "Threaded Inserts for Plastics Design Guide", SPIROL International, pp. 8-9 and 20-21
          https://uk.spirol.com/assets/files/ins-threaded-inserts-design-guide-uk.pdf

Measured pulls to hold these against are in data/pull_tests.json.
"""

from __future__ import annotations

import math

INSERT_SHARE = 0.26   # the least of insert_pull_out that a heat-set insert held in SPIROL's 24 tests, M2 to M6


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


def insert_pull_out(knurl_diameter: float, length: float, tensile_strength: float) -> float:
    """Pull that shears the plastic off round a heat-set insert: F = (St / sqrt 3) * pi * D * L.

    Source: CNCK, "Estimated shear failure calculation": tensile strength over sqrt 3, times "the cylinder where the
    metal meets the plastic". Units: mm, MPa in; N out. ``length`` leaves out a tapered or smooth nose.
    Assumes: the knurls fill, and the whole cylinder shears at once. Holds: as a ceiling. An M3 insert in printed PETG
    held 0.87 of it (CNCK); SPIROL's heat-set inserts in moulded nylon 6/6, 0.26 to 0.73 (worked here on the outside of
    the knurls and the whole length; the nylon's strength is a data sheet's, dry for the low figure and moist for the
    high). SPIROL says its test figures are for comparing inserts, not for predicting a part.
    """
    return tensile_strength / math.sqrt(3) * math.pi * knurl_diameter * length


def boss_tear_off(outer: float, hole: float, tensile_strength: float) -> float:
    """Pull that parts a round boss from what it stands on: F = St * pi / 4 * (D^2 - d^2).

    Source: TICONA p. 20, "Stress = load/area". Units: mm, MPa in; N out. Assumes: a straight pull shared evenly over a
    solid ring, a fillet at the foot. Holds: no torque and no side load; a screw being driven adds both.
    """
    return tensile_strength * math.pi / 4 * (outer**2 - hole**2)
