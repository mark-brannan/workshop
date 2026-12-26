"""Which way can a seated part come off? The form-closure check, on the meshes that get printed.

Three terms, used as fixture design and robot grasping use them:

- **form closure**: geometry alone blocks the motion; the part would have to break to move that way.
- **force closure**: only friction, gravity or a spring holds it.
- **free direction**: a direction the seated part can leave in.

    from shop.held import check_held, format_held
    h = check_held("brush-holder", holder, {"bare-mount": mount}, loads={"gravity": (0, 0, -1), "wipe drag": (1, 0, 0)})
    print(format_held(h))
    assert "+Z" not in [w.name for w in h.free]

A part is drawn a little clear of its mate, so at first it moves in every direction. That is **play**, not
freedom, and it is reported as play. But play can also open a way out: a hook that just catches lets go once the
part has shifted across. So each blocked direction is tried again from the ends of the play, and one that opens
is free, with the shift that opens it.

Which directions: the 26 along the axes, edges and corners of a cube; more with ``finer``. A joint that slides at 30°
would fall between them, and read as held. So the faces that block add their own directions, the lines
two of them share, which is where a part between flat faces can slide.

What it does not see: a way out that needs two moves larger than the play, or a move and a turn. "Blocked" means blocked
along every straight line tried. And the parts are rigid here: a snap that bends reads as blocked.
"""

from __future__ import annotations

import itertools
from dataclasses import dataclass, field

import numpy as np

from .contact import MARCH, OVERLAP, SLIVER, Solid, as_solid, as_solids, first_contact, first_touch, overlap

JOINT_MAX = 120   # directions taken from the joint's own faces, at most: a round face offers no end of them


@dataclass(frozen=True)
class Way:
    """One direction, and what stops the part along it."""
    name: str
    direction: tuple[float, float, float]
    play: float | None                   # mm until geometry blocks it; None: it never does, a free direction
    body: str | None = None              # what blocks it
    unhooked: float | None = None        # free: mm until the mates no longer hook, and at most rest against each other
    clear: float | None = None           # free: mm until the whole part is past the whole of the fixed bodies
    after: tuple[str, float] | None = None   # free only once the slip is taken up this way first: (direction, mm)

    @property
    def free(self) -> bool:
        return self.play is None


@dataclass(frozen=True)
class Load:
    name: str
    way: Way                             # the load's own direction
    verdict: str                         # "blocked": by geometry. "friction": a free direction lies near. "free": it is one
    nearest: Way | None = None           # the free direction nearest the load, and
    angle: float | None = None           # the degrees between them


@dataclass(frozen=True)
class Rock:
    name: str
    limit: float                         # degrees tried each way
    minus: float | None                  # degrees until geometry stops it, turning left-handed about the axis; None: nothing did
    plus: float | None                   # the same, right-handed


@dataclass
class Held:
    part: str
    fixed: list[str]
    sampled: int                         # directions asked for
    joint: int                           # directions the joint's own faces added
    ways: list[Way]
    loose_over: float
    friction_angle: float
    seated: dict[str, float]             # mm3 shared at the seated pose, for each fixed body it overlaps
    loads: list[Load] = field(default_factory=list)
    rocks: list[Rock] = field(default_factory=list)

    @property
    def free(self) -> list[Way]:
        return [w for w in self.ways if w.free]

    @property
    def blocked(self) -> list[Way]:
        """Stopped by geometry within the play a fit has."""
        return [w for w in self.ways if not w.free and w.play <= self.loose_over]

    @property
    def loose(self) -> list[Way]:
        """Stopped by geometry too, but only after more travel than a fit's play."""
        return [w for w in self.ways if not w.free and w.play > self.loose_over]

    @property
    def play(self) -> float:
        return max((w.play for w in self.blocked), default=0.0)

    @property
    def form_closed(self) -> bool:
        return not self.free

    def way(self, name: str) -> Way:
        return next(w for w in self.ways if w.name == name)


def direction_name(d) -> str:
    """``+X``, ``-X+Z`` for the 26; the unit vector for any other."""
    d = np.asarray(d, float) / np.linalg.norm(d)
    big = np.abs(d).max()
    if all(abs(c) < 1e-3 * big or abs(abs(c) - big) < 1e-3 * big for c in d):
        return "".join(("+" if c > 0 else "-") + a for c, a in zip(d, "XYZ") if abs(c) > big / 2)
    return "(" + ", ".join(f"{c + 0:.2f}" for c in np.round(d, 2)) + ")"


def directions(finer: int = 0) -> np.ndarray:
    """The 26 axis, edge and corner directions, and ``finer`` more spread evenly over the sphere."""
    cube = np.array(sorted((d for d in itertools.product((1, 0, -1), repeat=3) if any(d)), key=lambda d: np.abs(d).sum()), float)
    i = np.arange(finer)
    z, turn = 1 - (2 * i + 1) / max(finer, 1), i * np.pi * (3 - np.sqrt(5))
    r = np.sqrt(1 - z * z)
    ball = np.stack([r * np.cos(turn), r * np.sin(turn), z], axis=-1)
    return np.concatenate([cube / np.linalg.norm(cube, axis=1)[:, None], ball])


def _new(candidates, known, degrees):
    """The candidates, as unit vectors, more than ``degrees`` from every known direction and from each other."""
    out = []
    for c in candidates:
        size = np.linalg.norm(c)
        if size < 1e-3:
            continue
        c = c / size
        if all(np.linalg.norm(c - k) > np.radians(degrees) for k in itertools.chain(known, out)):
            out.append(c)
    return out


def _shared_lines(normals, fresh):
    """The lines pairs of faces share, both ways; and where every face runs along one line, the slopes across it too."""
    flat = np.linalg.matrix_rank(np.array(normals), tol=0.02) < 3
    for i, j in itertools.combinations(range(len(normals)), 2):
        if j < fresh:
            continue
        a, b = normals[i], normals[j]
        line = np.cross(a, b)
        for v in (line, np.cross(a, line), np.cross(b, line)) if flat else (line,):
            yield v
            yield -v


def _probe(part, fixed, sample, loose):
    """(directions, contacts, how many the joint's own faces added)."""
    dirs = list(sample)
    found = [first_contact(part, fixed, d) for d in dirs]
    normals, tried = [], 0
    for _ in range(4):                       # each round's blocked directions show faces the last one missed
        fresh = len(normals)
        normals += _new([n for c in found[tried:] if c and c.distance <= loose for n in c.normals], normals, 1.0)
        tried = len(found)
        room = JOINT_MAX - (len(dirs) - len(sample))
        more = _new(_shared_lines(normals, fresh), dirs, 0.5)[:room] if len(normals) > fresh and len(normals) > 1 else []
        if not more:
            break
        dirs += more
        found += [first_contact(part, fixed, d) for d in more]
    return dirs, found, len(dirs) - len(sample)


def _hooked(part, fixed, sample) -> bool:
    """Whether the mates still hold each other: no half of all directions is wholly free, as it is for a part that only rests."""
    leaving = [u for u in sample]
    known = {}
    while leaving:
        u = leaving[0]
        for i, d in enumerate(sample):
            if d @ u > 1e-6:
                if i not in known:
                    known[i] = first_contact(part, fixed, d) is not None
                if known[i]:
                    leaving = [v for v in leaving if v @ d <= 1e-6]
                    break
        else:
            return False
    return True


def _unhooked(part, fixed, d, clear, sample) -> float:
    """mm along the free direction ``d`` until the mates no longer hook, to 0.05."""
    if not _hooked(part, fixed, sample):
        return 0.0
    lo, hi = 0.0, clear
    while hi - lo > 0.05:
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if _hooked(part.shifted(mid * d), fixed, sample) else (lo, mid)
    return round(hi, 2)


def _clear(part, fixed, d) -> float:
    return max(0.0, max(float((s.tri @ d).max()) for s in fixed) - float((part.tri @ d).min()))


def check_held(name: str, part, fixed: dict, pose=None, *, loads: dict | None = None, rocks: dict | None = None, finer: int = 0,
               loose_over: float = 1.0, friction_angle: float = 85.0, rock_limit: float = 5.0) -> Held:
    """How ``part`` is held by the ``fixed`` bodies (name -> mesh), once ``pose`` has seated it.

    ``pose``           4 x 4 matrix from the part's own frame to the seated one, a turn and a shift; None: seated as it is
    ``loads``          name -> direction it pushes the part, in the seated frame
    ``rocks``          name -> (point, axis) to try rocking the part about, ``rock_limit`` degrees each way
    ``finer``          this many more directions, spread over the sphere
    ``loose_over``     mm: travel up to this before a stop is a fit's play; past it, the direction is listed as loose
    ``friction_angle`` degrees: a load this near a free direction pushes the part along it, and only friction resists
    """
    sample = directions(finer)
    solid, others = as_solid(name, part, pose), as_solids(fixed)
    dirs, found, joint = _probe(solid, others, sample, loose_over)

    def leaves(d, start: Solid, after=None) -> Way:
        clear = _clear(start, others, d)
        return Way(direction_name(d), tuple(d.tolist()), None, None, _unhooked(start, others, d, clear, sample[:26]), round(clear, 2), after)

    # the ends of the play: a stop no wider than the play may be missed from one of them
    ends = [(direction_name(d), c.distance, solid.shifted(np.asarray(d) * (c.distance - SLIVER / 2)))
            for d, c in zip(dirs[:26], found) if c and SLIVER < c.distance <= loose_over]
    play = max((e[1] for e in ends), default=0.0)

    def way(d, c) -> Way:
        if c is None:
            return leaves(d, solid)
        if c.width <= play:
            for first, far, moved in ends:
                if first_contact(moved, others, d) is None:
                    return leaves(d, moved, (first, round(far, 2)))
        return Way(direction_name(d), tuple(d.tolist()), round(c.distance, 3), c.body)

    ways = [way(d, c) for d, c in zip(dirs, found)]
    free = [w for w in ways if w.free]

    def load(n, v) -> Load:
        d = np.asarray(v, float) / np.linalg.norm(v)
        own = next((w for w in ways if np.linalg.norm(d - w.direction) < 1e-3), None) or way(d, first_contact(solid, others, d))
        if own.free:
            return Load(n, own, "free", own, 0.0)
        if not free:
            return Load(n, own, "blocked")
        near = max(free, key=lambda w: (round(float(np.dot(d, w.direction)), 6), w.after is None))
        angle = float(np.degrees(np.arccos(np.clip(np.dot(d, near.direction), -1, 1))))
        return Load(n, own, "friction" if angle <= friction_angle else "blocked", near, round(angle, 1))

    def rock(n, point, axis) -> Rock:
        stops = [first_touch(solid, others, point, axis, 0, s * rock_limit) for s in (-1, 1)]
        return Rock(n, rock_limit, *(None if s is None else round(abs(s[0]), 2) for s in stops))

    seated = {s.name: overlap(solid, s) for s in others}
    return Held(name, [s.name for s in others], len(sample), joint, ways, loose_over, friction_angle,
                {n: round(v, 3) for n, v in seated.items() if v > OVERLAP},
                [load(n, v) for n, v in (loads or {}).items()], [rock(n, *pa) for n, pa in (rocks or {}).items()])


def _names(ways, most) -> str:
    return " ".join(w.name for w in ways[:most]) + (f" and {len(ways) - most} more" if len(ways) > most else "")


def format_held(h: Held, most: int = 6) -> str:
    """The report as it is printed. ``most``: directions named one by one before the rest are counted."""
    lines = [f"held: {h.part} on {', '.join(h.fixed)} · {h.sampled} directions"
             + (f" + {h.joint} along the joint's own faces" if h.joint else "") + " · contact read off the faces, no march step"]
    for body, v in h.seated.items():
        lines.append(f"  WARNING  seated, it already shares {v:g} mm³ with {body}: check the pose; what follows may be wrong")
    if h.blocked:
        lines.append(f"  blocked by geometry (form closure)   {_names(h.blocked, most)}   play up to {h.play:.2f} mm")
    if h.loose:
        near, far = min(w.play for w in h.loose), max(w.play for w in h.loose)
        lines.append(f"  blocked, but loose                   {_names(h.loose, most)}   stops after {near:.1f} to {far:.1f} mm")
    for w in h.free[:most]:
        first = f", once shifted {w.after[1]:.2f} mm along {w.after[0]} within its play" if w.after else ""
        lines.append(f"  FREE  {w.name:<18} unhooked after {w.unhooked:.1f} mm, clear after {w.clear:.1f} mm{first}")
    if len(h.free) > most:
        lines.append(f"  FREE  and {len(h.free) - most} more: {_names(h.free[most:], 12)}")
    if h.free:
        lines.append("        nothing but friction, gravity or a spring holds it there (force closure)")
    else:
        lines.append("  no free direction: geometry holds it every way tried")
    if h.loads:
        said = []
        for x in h.loads:
            head = f"{x.name} ({x.way.name})"
            if x.verdict == "blocked":
                said.append(f"{head} blocked" + (f" after {x.way.play:.1f} mm" if x.way.play > h.loose_over else ""))
            elif x.verdict == "free":
                said.append(f"{head} FREE: friction only")
            else:
                said.append(f"{head} friction only: {x.angle:.0f}° from free {x.nearest.name}")
        lines.append("  loads   " + " · ".join(said) + f"   (friction only: within {h.friction_angle:g}° of a free direction)")
    for r in h.rocks:
        ways = [f"{s} {'free to ' + format(r.limit, 'g') if v is None else 'stops at ' + format(v, '.2f')}°" for s, v in (("-", r.minus), ("+", r.plus))]
        lines.append(f"  rocks about {r.name}   {' · '.join(ways)}   (marched, {MARCH:g} mm of arc at most when close)")
    return "\n".join(lines)
