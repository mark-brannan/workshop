"""Does a joint move through its whole range, and if not, what does it meet first, and where? The travel sweep.

A joint is a ``Hinge`` (a point on its axis, the axis, a range of degrees, right-handed) or a ``Slide`` (a direction, a
range of mm). 0 is the seated pose.

    from shop.travel import Hinge, check_travel, format_travel
    t = check_travel("flap", flap, {"duct-wall": wall}, Hinge((12, 0, 30), (0, 1, 0), 0, 95))
    print(format_travel(t))
    assert t.clear

The first contact is found between the steps, not at them: a slide's is read off the faces, exact; a hinge is
marched finely enough that nothing 0.1 mm thick is stepped past (``shop.contact``). The steps are where the shared
volume is measured, so the report says how badly the part hits as well as where.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .contact import MARCH, OVERLAP, SLIVER, Solid, as_solid, as_solids, first_contact, first_touch, overlap, pose_matrix, turned


@dataclass(frozen=True)
class Hinge:
    point: tuple[float, float, float]    # any point on the axis
    axis: tuple[float, float, float]
    lo: float = 0.0                      # degrees
    hi: float = 90.0
    name: str = "hinge"
    unit = "°"
    step = 1.0

    def at(self, value: float) -> np.ndarray:
        return turned(self.point, self.axis, value)

    def where(self) -> str:
        axis = np.asarray(self.axis, float)
        i = int(np.argmax(np.abs(axis)))
        if np.abs(np.delete(axis, i)).max() < 1e-9:
            sign = "-" if axis[i] < 0 else ""
            return f"axis {sign}{'XYZ'[i]} through " + ", ".join(f"{'XYZ'[k]} {self.point[k]:.1f}" for k in range(3) if k != i)
        return "axis ({:g}, {:g}, {:g}) through ({:g}, {:g}, {:g})".format(*self.axis, *self.point)


@dataclass(frozen=True)
class Slide:
    direction: tuple[float, float, float]
    lo: float = 0.0                      # mm
    hi: float = 10.0
    name: str = "slide"
    unit = " mm"
    step = 1.0

    def at(self, value: float) -> np.ndarray:
        d = np.asarray(self.direction, float)
        m = np.eye(4)
        m[:3, 3] = value * d / np.linalg.norm(d)
        return m

    def where(self) -> str:
        from .held import direction_name
        return f"along {direction_name(self.direction)}"


@dataclass(frozen=True)
class Meeting:
    at: float                            # degrees or mm
    body: str
    volume: float                        # mm3 shared at
    volume_at: float                     # the first step past the contact


@dataclass
class Travel:
    part: str
    joint: Hinge | Slide
    step: float
    march: float
    shared: list[tuple[float, dict[str, float]]]   # at each step, mm3 shared with each fixed body it overlaps
    meets: Meeting | None

    @property
    def clear(self) -> bool:
        """The whole range is clear."""
        return self.meets is None

    @property
    def clear_range(self) -> tuple[float, float]:
        """From the start of the range to the first contact, or to its end."""
        return self.joint.lo, self.joint.hi if self.meets is None else self.meets.at


def _first(part: Solid, others: list[Solid], joint, march) -> tuple[float, str] | None:
    start = part.moved(joint.at(joint.lo))
    for s in others:
        if overlap(start, s) > OVERLAP:
            return joint.lo, s.name
    if isinstance(joint, Hinge):
        return first_touch(part, others, joint.point, joint.axis, joint.lo, joint.hi, march)
    c = first_contact(start, others, joint.direction)
    # stopping against a face at the very end of the range is arriving, not meeting it
    return None if c is None or joint.lo + c.distance > joint.hi - SLIVER else (joint.lo + c.distance, c.body)


def check_travel(name: str, part, fixed: dict, joint: Hinge | Slide, pose=None, *, step: float | None = None, march: float = MARCH) -> Travel:
    """Sweep ``part``, seated by ``pose`` (as ``check_held``), through ``joint``'s range past the ``fixed`` bodies (name -> mesh)."""
    if not joint.hi > joint.lo:
        raise ValueError(f"{joint.name}: the range runs from {joint.lo:g} to {joint.hi:g}, which is no range")
    step = step or joint.step
    solid, others = as_solid(name, part, pose_matrix(pose)), as_solids(fixed)
    at = np.append(np.arange(joint.lo, joint.hi - 1e-9, step), joint.hi)
    shared = []
    for v in at:
        placed = solid.moved(joint.at(v))
        shared.append((float(v), {s.name: round(o, 3) for s in others if (o := overlap(placed, s)) > OVERLAP}))
    first = _first(solid, others, joint, march)
    meets = None
    if first:
        value, body = first
        volume_at, volume = next(((v, s[body]) for v, s in shared if v >= value - 1e-9 and body in s), (joint.hi, 0.0))
        meets = Meeting(round(value, 2), body, volume, volume_at)
    return Travel(name, joint, step, march, shared, meets)


def format_travel(t: Travel) -> str:
    """The report as it is printed."""
    j, u = t.joint, t.joint.unit
    found = f"marched between them, {t.march:g} mm of arc at most when close" if isinstance(j, Hinge) else "contact read off the faces between them"
    head = f"travel: {t.part} about its {j.name}" if isinstance(j, Hinge) else f"travel: {t.part} on its {j.name}"
    out = f"{head} ({j.where()}) · {j.lo:g}{u} to {j.hi:g}{u} · {t.step:g}{u} steps, {found}\n"
    if t.meets is None:
        return out + f"  clear the whole range, {j.lo:g}{u} to {j.hi:g}{u}"
    m = t.meets
    clear = f"clear {j.lo:g}{u} to {m.at:.1f}{u}" if m.at > j.lo else "never clear"
    return out + f"  {clear} · meets {m.body} at {m.at:.1f}{u} ({m.volume:.1f} mm³ shared at {m.volume_at:g}{u})"
