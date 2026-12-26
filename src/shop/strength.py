"""Will this arm survive being flexed, and what load breaks it? Published formulas applied to a printed mesh.

    shop snap <length> <thickness> <width> <flex> [material] [--lead DEG] [--return DEG]

``check_arm`` cuts a mesh, in the pose it prints in, square to an arm's axis and finds the cut that governs;
``check_joint`` asks what pulls a cleat or dovetail apart. Both return data; ``text`` words it. A result is a finding
to read and to try in a vise. It never fails a build.

Every number rests on the maker's data sheets and moulding guides in ``shop.formulas``: pencil until a part has been
broken here and compared.
"""

from __future__ import annotations

import json
import math
import sys
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from .formulas import layers, section, snap
from .formulas.materials import Value, material

PROFILES = Path(__file__).resolve().parents[2] / "profiles"
G = 9.81
ROOT_SHARE = 0.15   # a governing cut within this share of the arm's length of its root is called the root
WORDS = {
    "along": "the arm lies along the layers: bending is carried in-plane",
    "across": "the arm stands up across the layers: bending pulls them apart",
    "between": "the layers cross the arm at a slant: judged between in-plane and across-layer strength",
}


@dataclass(frozen=True)
class Profile:
    """What the slicer puts in a section: a shell ``wall`` thick round a core at ``infill``."""

    name: str
    walls: int
    wall: float     # mm, all the walls together
    infill: float   # a fraction

    @classmethod
    def load(cls, name: str, infill: float | None = None) -> Profile:
        p = json.loads((PROFILES / f"{name}.json").read_text())
        n = int(p["wall_loops"])
        wall = float(p["outer_wall_line_width"]) + (n - 1) * float(p["inner_wall_line_width"])
        return cls(name, n, wall, float(p["sparse_infill_density"].rstrip("%")) / 100 if infill is None else infill)


@dataclass(frozen=True)
class Arm:
    """An arm in the mesh's own coordinates: ``root`` where it leaves the body, ``tip`` where the load bears.

    ``bend``    the way the tip moves.
    ``window``  (along bend, across it) mm: only plastic inside this box round the axis counts; else the piece nearest it.
    ``fillet``  the root fillet's radius on the stretched face, 0 for a square corner, None if unknown.
    ``base``    how the arm is rooted, one of ``snap.Q_CURVES``; None for a rigid wall, the cautious reading.
    """

    name: str
    root: tuple[float, float, float]
    tip: tuple[float, float, float]
    bend: tuple[float, float, float]
    window: tuple[float, float] | None = None
    fillet: float | None = None
    base: str | None = None


@dataclass(frozen=True)
class Cut:
    at: float           # mm from the root
    thickness: float    # along the bend
    width: float        # across it
    c: float            # outer fibre from the neutral axis
    inertia: float      # mm4, the core counted at its infill
    area: float         # mm2, the same
    solid: bool


@dataclass
class ArmReport:
    arm: Arm
    material: str
    profile: Profile
    length: float
    angle: float                 # degrees between the arm and print Z
    layers: str                  # along | across | between
    governs: Cut
    where: str                   # "root", or how far out from it
    limit_load: Value            # N at the tip: the governing cut reaches the plastic's tensile strength
    break_load: Value            # N at the tip: it reaches the strength of a bar bent to breaking, or shears
    shears: bool                 # a stubby arm shears off before it bends through
    q: float = 1.0
    corner: float | None = None  # the stress factor in the root's corner
    flex: float | None = None
    strain: float | None = None
    once: Value | None = None
    repeated: Value | None = None
    breaks_at: Value | None = None
    verdict: str | None = None   # WITHIN | WITHIN ONCE | UNSURE | OVER
    press: float | None = None   # N, sideways at the tip, to hold the flex
    push_in: Value | None = None
    pull_out: Value | None = None
    lead: float | None = None
    ret: float | None = None
    friction: Value | None = None
    notes: list[str] = field(default_factory=list)


@dataclass
class JointReport:
    name: str
    material: str
    flank: float                 # degrees off the pull
    overlap: float               # mm the parts hook past each other, measured along the pull
    weight: float                # N on the flanks
    opens_freely: bool           # the flanks all lean one way, so it climbs out along them without bending
    friction: Value
    locks_at: float              # the friction at which it holds whatever the pull
    free_pull: Value             # N: rides up its flanks, only the weight on them
    held_pull: Value             # N: kept from rising, the weakest hook breaks
    weakest: ArmReport
    sensitive_to: str = ""


def _angled(m: dict[str, Value], key: str, angle: float) -> Value:
    """A property at the arm's angle to the layers. A slanted arm's cautious end is the weaker pure direction."""
    a, x = m[f"{key}_along"], m[f"{key}_across"]
    mid, lo, hi = (layers.at_angle(getattr(a, k), getattr(x, k), angle) for k in ("value", "low", "high"))
    if 1 < angle < 89:
        lo = min(lo, x.low, a.low)
    return Value(mid, lo, hi, a.unit, "pencil", tuple(dict.fromkeys(a.source + x.source)))


def _frame(arm: Arm):
    root, tip = np.asarray(arm.root, float), np.asarray(arm.tip, float)
    length = float(np.linalg.norm(tip - root))
    axis = (tip - root) / length
    bend = np.asarray(arm.bend, float)
    bend = bend - bend @ axis * axis
    bend /= np.linalg.norm(bend)
    return length, axis, np.array([bend, np.cross(axis, bend), axis])


def _cut(poly, at: float, profile: Profile) -> Cut:
    """One cut's bending properties about its own centroid, x being the way it bends. Separate pieces bend side by side."""
    inertia = c = area = hollow = 0.0
    solid = True
    for p in getattr(poly, "geoms", [poly]):
        s = section.polygon(p.exterior.coords, [h.coords for h in p.interiors])
        i = s.iy
        core = p.buffer(-profile.wall, join_style="mitre")
        if not core.is_empty and profile.infill < 1:
            solid = False
            for k in getattr(core, "geoms", [core]):
                ks = section.polygon(k.exterior.coords, [h.coords for h in k.interiors])
                i -= (1 - profile.infill) * (ks.iy + ks.area * (ks.cx - s.cx) ** 2)
                hollow += (1 - profile.infill) * ks.area
        x0, _, x1, _ = p.bounds
        inertia, c, area = inertia + i, max(c, x1 - s.cx, s.cx - x0), area + s.area
    x0, _, x1, _ = poly.bounds
    return Cut(at, x1 - x0, area / (x1 - x0), c, inertia, area - hollow, solid)


def cuts(mesh, arm: Arm, profile: Profile, stations: int = 24) -> list[Cut]:
    """Sections square to the arm, from just off its root to just short of its tip."""
    from shapely.geometry import Point, box

    from .thinwall import section as level

    length, _, rot = _frame(arm)
    m = mesh.copy()
    t = np.eye(4)
    t[:3, :3], t[:3, 3] = rot, -rot @ np.asarray(arm.root, float)
    m.apply_transform(t)   # the arm now stands on z 0 at the origin and bends along x
    out = []
    for at in np.linspace(0.02, 0.98 * length, stations):
        poly = level(m, float(at))
        if arm.window:
            w, h = arm.window
            poly = poly.intersection(box(-w / 2, -h / 2, w / 2, h / 2))
        pieces = [p for p in getattr(poly, "geoms", [poly]) if p.area > 1e-3]
        if not arm.window and pieces:
            pieces = [min(pieces, key=lambda p: p.distance(Point(0, 0)))]
        if not pieces:
            raise ValueError(f"{arm.name}: nothing to cut {at:.1f} mm from the root; check root, tip and window")
        from shapely.geometry import MultiPolygon

        out.append(_cut(MultiPolygon(pieces) if len(pieces) > 1 else pieces[0], float(at), profile))
    return out


def _axial(press: float, angle: float, mu: Value) -> Value:
    f = [snap.axial_force(press, angle, x) for x in (mu.value, mu.low, mu.high)]
    return Value(*f, "N", "pencil", mu.source)


def _verdict(strain: float, once: Value, repeated: Value) -> str:
    if strain > once.high:
        return "OVER"
    if strain > once.low:
        return "UNSURE"
    return "WITHIN ONCE" if strain > repeated.low else "WITHIN"


def check_arm(mesh, arm: Arm, material_name: str = "ASA", profile: str | Profile = "asa", flex: float | None = None,
              lead: float | None = None, ret: float | None = None) -> ArmReport:
    """An arm of ``mesh`` (in its print pose, layers square to Z): the load that breaks it, and, given ``flex`` (mm the
    tip must move), the strain at its root against what the plastic stands.

    ``lead`` and ``ret`` are the snap's lead-in and return angles off the direction it is pushed, for the push-in and
    pull-out force. The arm is worked as a beam bent by a load at its tip, its section as cut at every station.
    """
    m = material(material_name)
    prof = Profile.load(profile) if isinstance(profile, str) else profile
    length, axis, _ = _frame(arm)
    angle = math.degrees(math.acos(min(1.0, abs(float(axis[2])))))
    way = "across" if angle <= 15 else "along" if angle >= 75 else "between"
    cs = cuts(mesh, arm, prof)
    gov = max(cs, key=lambda k: (length - k.at) * k.c / k.inertia)
    lever = length - gov.at

    tensile, bending = _angled(m, "tensile_strength", angle), _angled(m, "bending_strength", angle)
    # square across, a cut carries 2/3 of its area times the shear strength (a rectangle's parabolic shear), and the
    # shear strength is the tensile one over sqrt 3 (formulas/screw.py, DUPONT p. 68)
    shear = [t / math.sqrt(3) * gov.area / 1.5 for t in tensile[:3]]

    def load(strength: Value) -> Value:
        n = [min(s * gov.inertia / (gov.c * lever), v) for s, v in zip(strength[:3], shear)]
        return Value(*n, "N", "pencil", strength.source)

    ratio = length / gov.thickness
    r = ArmReport(
        arm, material_name, prof, length, angle, way, gov,
        "root" if gov.at <= ROOT_SHARE * length else f"{gov.at:.1f} mm out",
        load(tensile), load(bending), shears=shear[0] < bending.value * gov.inertia / (gov.c * lever),
        q=snap.q_factor(arm.base, ratio) if arm.base else 1.0,
    )
    if arm.fillet is not None and r.where == "root":
        r.corner = snap.fillet_factor(arm.fillet, gov.thickness)
        if arm.fillet / gov.thickness < snap.FILLET[0][0]:
            r.notes.append(f"a square corner: the stress there is at least {r.corner:.1f} times the plain figure")
    if ratio < snap.Q_RATIOS[0]:
        r.notes.append(f"stubby: {ratio:.1f} times as long as thick, under the {snap.Q_RATIOS[0]} the "
                       "beam formulas reach; take its loads as an order of magnitude")
    if flex is None:
        return r
    # the tip's movement under 1 N, summed over the cuts, sets the force this flex takes (E cancels out of the strain)
    e = _angled(m, "tensile_modulus", angle)
    x = np.array([0.0, *(k.at for k in cs), length])
    f = np.array([(length - k.at) ** 2 / k.inertia for k in cs])
    per_newton = float(np.trapezoid(np.array([f[0], *f, 0.0]), x)) / e.value * r.q
    r.flex, r.press = flex, flex / per_newton
    r.strain = r.press * lever * gov.c / (e.value * gov.inertia)
    r.once, r.repeated = _angled(m, "snap_strain_once", angle), _angled(m, "snap_strain_repeated", angle)
    r.breaks_at = _angled(m, "bending_strain_at_break", angle)
    r.verdict = _verdict(r.strain, r.once, r.repeated)
    r.friction, r.lead, r.ret = m["friction"], lead, ret
    if lead is not None:
        r.push_in = _axial(r.press, lead, r.friction)
    if ret is not None:
        r.pull_out = _axial(r.press, ret, r.friction)
    return r


def check_joint(name: str, hooks: list[ArmReport], flank: float, overlap: float, weight: float,
                opens_freely: bool) -> JointReport:
    """What pulls a cleat or dovetail apart across its slide axis.

    ``hooks`` are ``check_arm`` reports of the parts that catch, loaded where the flanks bear. ``flank`` is the
    flanks' angle off the pull, ``weight`` the newtons sitting on them. ``opens_freely``: the flanks all lean one way,
    so the joint can climb out along them; else it must spread or break. The joint is treated as a snap whose return
    face is the flank (``snap.cleat_pull``).
    """
    mu = material(hooks[0].material)["friction"]
    free = Value(*(snap.cleat_pull(weight, flank, x) for x in (mu.value, mu.low, mu.high)), "N", "pencil", mu.source)
    weakest = min(hooks, key=lambda h: h.break_load.value)
    held = Value(*(snap.cleat_pull(b, flank, x) for b, x in
                   zip(weakest.break_load[:3], (mu.value, mu.low, mu.high))), "N", "pencil", mu.source)
    return JointReport(name, hooks[0].material, flank, overlap, weight, opens_freely, mu, snap.locking_friction(flank),
                       free, held, weakest, "friction, then the weight on the flanks" if opens_freely
                       else "friction, then the strength of the plastic between its layers")


def _n(v: float) -> str:
    return "locks" if math.isinf(v) else f"{v:.2g} N" if v < 10 else f"{v:.0f} N"


def _span(v: Value) -> str:
    if math.isinf(v.low):
        return "locks: it breaks before it slides"
    if math.isinf(v.value):
        return "locks: this face is too steep to slide at that friction"
    return _n(v.value) if v.low == v.high else f"{_n(v.value)} ({_n(v.low).removesuffix(' N')} to {_n(v.high)})"


def _rough(v: float) -> str:   # one significant figure
    return "no limit (locks)" if math.isinf(v) else f"{float(f'{v:.0e}'):.0f} N"


def _pct(v: float) -> str:
    return f"{100 * v:.1f} %"


def text(r: ArmReport | JointReport) -> str:
    if isinstance(r, JointReport):
        return _joint_text(r)
    g, p = r.governs, r.profile
    fill = (f"solid (under {2 * p.wall:.1f} mm: no infill)" if g.solid and p.infill < 1 else
            "solid" if g.solid else f"a {p.wall:.1f} mm shell round {p.infill:.0%} infill (pencil)")
    at = "at the root" if r.where == "root" else r.where
    out = [f"strength: {r.arm.name} · {r.material} (pencil: makers' data sheets) · {p.name} profile, {p.walls} walls",
           f"  {'section ' + at:<20} {g.width:.1f} x {g.thickness:.1f} mm, {fill}; {r.length:.1f} mm to the load",
           f"  layers               {WORDS[r.layers]}" + (f" ({r.angle:.0f}° off print Z)" if r.layers == "between" else "")]
    if r.strain is not None:
        soft = f" (its wall gives too, Q {r.q:.2f})" if r.q > 1 else ""
        out += [f"  {f'flex {r.flex:.3g} mm':<20} strain {at} {_pct(r.strain)}{soft}   "
                f"limit {_pct(r.once.value)} once ({_pct(r.once.low)} to {_pct(r.once.high)}), "
                f"{_pct(r.repeated.value)} repeatedly   {r.verdict}"]
        past = "past" if r.layers == "along" else "near"
        if r.corner:
            out += [f"  corner               {r.corner:.1f} times that in the root's corner: {_pct(r.strain * r.corner)}; "
                    f"a smooth bar breaks {past} {_pct(r.breaks_at.value)}"]
        else:
            out += [f"  breaking             a smooth bar breaks {past} {_pct(r.breaks_at.value)}"]
        ways = [f"{label} {_span(v)}" for label, v in (("push in", r.push_in), ("pull out", r.pull_out)) if v]
        if ways:
            angles = "; ".join(f"{n} {a:.0f}°" for n, a in (("lead-in", r.lead), ("return", r.ret)) if a is not None)
            out += [f"  {' · '.join(ways)}   (friction {r.friction.value:g}, {r.friction.low:g} to "
                    f"{r.friction.high:g}, pencil; {angles})"]
    b = r.break_load
    low = b.low / (r.corner or 1)
    how = "shear off" if r.shears else "fail"
    out += [f"  starts to give       from about {r.limit_load.low / G:.1f} kg at the tip, by tensile strength; less if left loaded (creep is not in this)",
            f"  try it: clamp the body, hang {b.value / G:.1f} kg ({b.value:.0f} N) at the tip; predicted to {how} {at}"
            + (f", from {low / G:.1f} kg if the corner starts it" if r.corner else "")]
    return "\n".join(out + [f"  note: {n}" for n in r.notes])


def _joint_text(r: JointReport) -> str:
    w = r.weakest
    out = [f"strength: {r.name} · {r.material} (pencil: makers' data sheets)",
           f"  joint                flanks {r.flank:.0f}° off the pull, hooked {r.overlap:.1f} mm; {1000 * r.weight / G:.0f} g "
           "sits on them"]
    if r.opens_freely:
        out += ["  way out              the flanks all lean the same way: it climbs out along them, nothing bends or breaks",
                f"  pull off             {_span(r.free_pull)}   (friction {r.friction.value:g}, {r.friction.low:g} to "
                f"{r.friction.high:g}, pencil)   GOVERNS: weight and friction, not strength",
                f"  kept from rising     about {_rough(r.held_pull.value)}, where the {w.arm.name} "
                f"{'shears off' if w.shears else 'breaks'}"]
    else:
        out += ["  way out              none without bending: the flanks lean against each other",
                f"  pull off             {_span(r.held_pull)}   GOVERNS: the {w.arm.name}, at its {w.where}"]
    out += [f"  most sensitive to    {r.sensitive_to}; at friction {r.locks_at:.2f} the flanks lock and it holds"]
    k = r.free_pull if r.opens_freely else r.held_pull
    out += [f"  try it: clamp the mount, pull square to it with a scale; predicted to let go at {_n(k.value)} "
            f"({1000 * k.value / G:.0f} g)" if math.isfinite(k.value) else "  try it: pull square to the mount"]
    notes = [f"{w.arm.name}: {n}" for n in w.notes] + ["a tight fit adds grip that is not counted here"]
    return "\n".join(out + [f"  note: {n}" for n in notes])


def main(argv: list[str]) -> int:
    """``shop snap``: the bare formula for a straight rectangular arm, in-plane and across the layers."""
    opts, args = {}, list(argv)
    for flag in ("--lead", "--return"):
        if flag in args[:-1]:
            i = args.index(flag)
            opts[flag] = float(args[i + 1])
            del args[i:i + 2]
    try:
        if len(args) < 4:
            raise ValueError("four sizes, in mm")
        length, thick, width, flex = (float(a) for a in args[:4])
        name = args[4].upper() if len(args) > 4 else "ASA"
        m = material(name)
    except (ValueError, KeyError) as e:
        print(f"{e.args[0]}\nusage: shop snap <length> <thickness> <width> <flex> [ASA|ASA-CF|ABS] [--lead DEG] [--return DEG]")
        return 2
    s = snap.strain(flex, length, thick)
    print(f"snap: {length:g} long, {thick:g} thick, {width:g} wide, flexed {flex:g} mm · {name} (pencil) · strain at root {_pct(s)}")
    for way, words in (("along", "lying along the layers"), ("across", "standing up across them")):
        once, rep = m[f"snap_strain_once_{way}"], m[f"snap_strain_repeated_{way}"]
        press = snap.deflection_force(s, length, width * thick**2 / 6, m[f"tensile_modulus_{way}"].value)
        line = (f"  {words:24s} limit {_pct(once.value)} once ({_pct(once.low)} to {_pct(once.high)}), "
                f"{_pct(rep.value)} repeatedly   {_verdict(s, once, rep)}   press {_n(press)}")
        for flag, label in (("--lead", "push in"), ("--return", "pull out")):
            if flag in opts:
                line += f" · {label} {_span(_axial(press, opts[flag], m['friction']))}"
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
