"""Footing warning: a body that stands tall on a narrow foot, which a nozzle strike or a curling layer can tip.

The foot's width is its mean width: bed contact area over the contact's length. A long keel peels up along
its length, so one wide spot (a web in a crotch) does not make it stand.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np

from .thinwall import section

RATIO = 2.5   # height over mean foot width; the k2-plus-y that tipped was 3.0, its fix 1.5; the wiper that stood beside it, 2.6


def mean_width(contact) -> float:
    """Bed contact area over the long side of its minimum rotated rectangle."""
    if contact.is_empty or contact.area <= 0:
        return 0.0
    x, y = contact.minimum_rotated_rectangle.exterior.coords.xy
    length = max(np.hypot(x[1] - x[0], y[1] - y[0]), np.hypot(x[2] - x[1], y[2] - y[1]))
    return contact.area / length


def tips(contact, height: float) -> bool:
    return height > RATIO * mean_width(contact)


def warnings(stl: Path | str) -> list[str]:
    import trimesh

    mesh = trimesh.load(stl)
    if not hasattr(mesh, "face_normals"):
        return []
    out = []
    for body in mesh.split(only_watertight=False):
        z0, z1 = body.bounds[:, 2]
        contact = section(body, float(z0) + 0.1)
        if tips(contact, float(z1 - z0)):
            c = body.bounds.mean(axis=0)
            out.append(f"stands {z1 - z0:.1f} mm tall on a foot {mean_width(contact):.1f} mm wide on average "
                       f"({contact.area:.0f} mm² on the bed), near x {c[0]:.1f} y {c[1]:.1f}: a nozzle strike or a "
                       f"curling layer can tip it; widen the foot, and a full brim")
    return out
