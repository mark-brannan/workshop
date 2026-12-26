"""Cantilever snap-fits: strain, force, fillets, push-in and pull-out.

Sources
  BAYER  "Snap-Fit Joints for Plastics, A Design Guide", Bayer MaterialScience LLC, 2005 (date from the PDF's title)
         https://fab.cba.mit.edu/classes/S62.12/people/vernelle.noel/Plastic_Snap_fit_design.pdf
  BASF   "Snap-Fit Design Manual", BASF Corporation, 2007
         https://web.archive.org/web/20151228110126id_/http://web.mit.edu/2.75/resources/random/Snap-Fit%20Design%20Manual.pdf

Units: mm, N, MPa, strain as a fraction, angles in degrees.
"""

from __future__ import annotations

import math

# BAYER p. 9, Table 1, column D (any section): deflection = k * strain * length^2 / c, c the outer fibre's distance
# from the neutral axis. For a rectangle c = h/2, which gives the table's column A: 0.67, 1.09, 0.86 (0.67 is 2/3 rounded).
TAPERS = {"constant": 1 / 3, "half_thickness": 0.545, "quarter_width": 0.43}

# BASF p. IV-2, Figure IV-1, "Uniform Beam, Q Factor", read off the PDF's curves by pixel, about +/-0.03 (more where
# they are steep, under a ratio of 2.5). Keys: how the arm is rooted. "end" and "in_plane" are the arm at a plate's free
# end, standing up or lying in the plate's own plane.
Q_RATIOS = (1.8, 2.1, 2.5, 3.1, 3.57, 4.1, 5.1, 6.1, 7.1, 8.1, 9.1, 10.1, 10.9)
Q_CURVES = {
    "block": (1.44, 1.33, 1.24, 1.17, 1.13, 1.11, 1.09, 1.07, 1.05, 1.04, 1.03, 1.02, 1.02),      # 1: on a solid wall
    "plate": (1.89, 1.68, 1.50, 1.35, 1.28, 1.25, 1.21, 1.17, 1.13, 1.11, 1.08, 1.06, 1.06),      # 2: inside a plate
    "plate_edge": (2.15, 1.86, 1.64, 1.47, 1.40, 1.35, 1.30, 1.26, 1.22, 1.18, 1.16, 1.14, 1.13),  # 3: on a plate's edge
    "end": (5.34, 4.39, 3.50, 2.72, 2.42, 2.20, 1.94, 1.76, 1.62, 1.52, 1.44, 1.38, 1.34),         # 4
    "in_plane": (6.72, 5.27, 4.04, 3.02, 2.60, 2.34, 2.05, 1.87, 1.74, 1.64, 1.57, 1.51, 1.47),    # 5
}

# BAYER p. 8, Fig. 9, read off the curve by pixel, about +/-0.05. (fillet radius / arm thickness, stress factor)
FILLET = ((0.1, 2.94), (0.2, 2.29), (0.3, 1.97), (0.4, 1.76), (0.5, 1.65), (0.6, 1.57), (0.8, 1.46), (1.0, 1.41),
          (1.2, 1.38), (1.4, 1.34))


def _interp(x: float, xs, ys) -> float:
    if x <= xs[0]:
        return ys[0]
    for x0, x1, y0, y1 in zip(xs, xs[1:], ys, ys[1:]):
        if x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return ys[-1]


def strain(deflection: float, length: float, thickness: float, taper: str = "constant", q: float = 1.0) -> float:
    """Strain in the outer fibre at the root of a rectangular arm bent by ``deflection`` at its tip.

    strain = 1.5 * thickness * deflection / (length^2 * q) for a constant section.
    Source: BASF p. IV-4, "Maximum strain (@ base)"; BAYER p. 9, Table 1, column A, designs 1 to 3 for the tapers
    ("half_thickness": h falls to h/2 at the tip; "quarter_width": b falls to b/4).
    Units: mm in, a fraction out.
    Assumes: a straight arm, a load at its tip, the wall rigid but for ``q`` (``q_factor``), no stress raiser.
    Holds: BASF p. IV-1 takes the rigid-wall form (q = 1) as valid past a length of about 10 thicknesses; shorter arms
    need q, whose chart starts at about 1.5. The BASF q curves used here are for a constant section only.
    """
    return deflection * (thickness / 2) / (TAPERS[taper] * length**2 * q)


def deflection(strain: float, length: float, c: float, taper: str = "constant", q: float = 1.0) -> float:
    """Tip deflection that puts ``strain`` at the root, for any section whose outer fibre is ``c`` from its neutral axis.

    y = k * strain * length^2 * q / c, k = 1/3, 0.55 (table) or 0.43 by taper. Here k for half_thickness is 0.545, so
    a rectangle gives the table's own 1.09.
    Source: BAYER p. 9, Table 1, column D; q from BASF p. IV-4. Units: mm, strain a fraction.
    Assumes and holds: as ``strain``.
    """
    return TAPERS[taper] * strain * length**2 * q / c


def deflection_force(strain: float, length: float, section_modulus: float, modulus: float) -> float:
    """Force square to the arm at its tip that puts ``strain`` at the root: P = Z * E * strain / length.

    Source: BAYER p. 9, Table 1, bottom row; BASF p. IV-4 (Z = b * t^2 / 6 for a rectangle).
    Units: mm, mm3, MPa in; N out.
    Assumes: E is the secant modulus at that strain (BAYER p. 12); a data sheet's tensile modulus reads high at large
    strain, so the force does too. Holds: for all three tapers, Z taken at the root.
    """
    return section_modulus * modulus * strain / length


def axial_force(press: float, angle: float, friction: float) -> float:
    """Force along the joint's axis that rides a face over its mate against a sideways force ``press``.

    W = press * (mu + tan a) / (1 - mu * tan a). ``angle`` is the face's own, off the direction of travel: the lead-in
    angle pushing in, the return angle pulling out. Infinite where mu * tan a reaches 1: the face locks, and
    something breaks before it slides.
    Source: BAYER p. 14, "Mating Force" (and the same form for separation, angle a'); BASF p. IV-4. Units: N, degrees.
    Assumes: the full deflection and the angle act together, dry friction, one arm. Holds: 0 <= angle < 90.
    """
    t = math.tan(math.radians(angle))
    if angle >= 90 or friction * t >= 1:
        return math.inf
    return press * (friction + t) / (1 - friction * t)


def locking_friction(angle: float) -> float:
    """The friction at which a face at ``angle`` off the direction of travel locks: 1 / tan(angle).

    Source: the zero of the denominator in BAYER p. 14, "Mating Force". Units: degrees in. Holds: 0 < angle <= 90.
    """
    return 0.0 if angle >= 90 else 1 / math.tan(math.radians(angle))


def cleat_pull(press: float, flank: float, friction: float) -> float:
    """Force that pulls a dovetail or cleat apart across its slide axis.

    ASSUMPTION, not in the source: the joint is treated as a snap whose return face is the flank, so this is
    ``axial_force`` with the return angle set to the flank's angle off the direction of pull.
    ``press`` is whatever holds the flanks together sideways. Where the joint must spread to let go, that is the force
    to spread it by the overlap (``deflection_force``). Where the flanks all lean one way the joint can climb out along
    them without spreading, and ``press`` is only the weight on them.
    Source: BAYER p. 14, for the form. Units: N, degrees. Holds: as ``axial_force``.
    """
    return axial_force(press, flank, friction)


def q_factor(base: str, ratio: float) -> float:
    """Deflection magnification factor Q: how much farther an arm's tip moves because the wall it stands on bends too.

    ``base`` is one of Q_CURVES, ``ratio`` the arm's length over its thickness.
    Source: BASF p. IV-2, Figure IV-1, read off the chart. The manual's worked examples read Q about 0.1 higher than its
    own curves (2.07 against 1.96 for "end" at 5.0; 2.7 against 2.60 for "in_plane" at 3.57).
    Assumes: a constant rectangular section, wall and arm of the same material and like thickness.
    Holds: ratio 1.8 to 10.9 here; outside it the nearest end's value is returned.
    """
    return _interp(ratio, Q_RATIOS, Q_CURVES[base])


def fillet_factor(radius: float, thickness: float) -> float:
    """Stress at a filleted root over the plain bending stress there.

    Source: BAYER p. 8, Fig. 9, "Effects of a fillet radius on stress concentration", read off the curve.
    Units: mm. Assumes: an arm of constant thickness standing square on its wall, the same radius each side.
    Holds: radius/thickness 0.1 to 1.4. Under 0.1 the chart stops at 2.94 and climbs, so read that as "at least".
    """
    return _interp(radius / thickness, *zip(*FILLET))
