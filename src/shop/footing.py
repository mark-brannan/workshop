"""Footing warning: a body that stands tall on a narrow foot, which a nozzle strike or a curling layer can tip.

The foot's width is its mean width: bed contact area over the contact's length. A long keel peels up along
its length, so one wide spot (a web in a crotch) does not make it stand.
"""

from __future__ import annotations

import zipfile
from pathlib import Path

import numpy as np

from .thinwall import LINE, section

RATIO = 2.5   # height over mean foot width; the k2-plus-y that tipped was 3.0, its fix 1.5; the wiper that stood beside it, 2.6

# The slice guard (`shop slice`): a part over RATIO is refused without a full brim. Pencil thresholds, 2026-12-07.
GRIP = 0.90            # share of the part's first-layer outline a modelled brim must lie within one line (LINE) of
BRIM_TOP = 0.5         # an object no taller than this, on the bed, is a modelled brim
BRIM_WIDTH = 5.0       # Orca's brim_width at least this, mm
FULL_BRIMS = ("outer_only", "outer_and_inner")   # Orca brim types that run the whole outer outline; ears and auto do not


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


def first_layer(body):
    z0 = float(body.bounds[0, 2])
    return section(body, z0 + 0.1)


def grip(contact, brims) -> float:
    """Share of the contact's outer outline that lies within one line of a modelled brim's first layer."""
    from shapely.geometry import MultiLineString

    polys = getattr(contact, "geoms", [contact])
    outline = MultiLineString([p.exterior for p in polys if not p.is_empty])
    if outline.length <= 0 or brims.is_empty:
        return 0.0
    return outline.intersection(brims.buffer(LINE)).length / outline.length


def orca_brim(settings: dict, overrides: dict) -> tuple[str, float]:
    """The brim type and width Orca applies to one object: its own override, else the project's."""
    kind = overrides.get("brim_type", settings.get("brim_type", "no_brim"))
    width = overrides.get("brim_width", settings.get("brim_width", 0))
    width = width[0] if isinstance(width, list) else width
    return kind, float(width or 0)


def refusals(threemf: Path | str) -> list[str]:
    """Each part in a sliced 3MF over the tip ratio with no full brim: a line naming it, its height, mean foot, ratio and brim."""
    from shapely import unary_union

    from . import threemf as mf

    with zipfile.ZipFile(threemf) as z:
        settings = mf.read_settings(z)
    parts, brims = [], []
    for obj in mf.objects(threemf):
        bodies = obj.mesh.split(only_watertight=False) or [obj.mesh]
        for i, body in enumerate(bodies):
            name = obj.name if len(bodies) == 1 else f"{obj.name} body {i + 1}"
            z0, z1 = (float(v) for v in body.bounds[:, 2])
            if z0 <= 0.1 and z1 <= BRIM_TOP:
                brims.append(first_layer(body))
            else:
                parts.append((name, obj.settings, body, z1 - z0))
    ring = unary_union(brims) if brims else None
    out = []
    for name, overrides, body, height in parts:
        contact = first_layer(body)
        if not tips(contact, height):
            continue
        kind, width = orca_brim(settings, overrides)
        if kind in FULL_BRIMS and width >= BRIM_WIDTH:
            continue
        g = grip(contact, ring) if ring is not None else 0.0
        if g >= GRIP:
            continue
        foot = mean_width(contact)
        ratio = height / foot if foot else float("inf")
        out.append(f"{name}: {height:.1f} mm tall on a {foot:.1f} mm mean foot, ratio {ratio:.1f} (limit {RATIO}); "
                   f"Orca brim {kind} {width:g} mm (needs {' or '.join(FULL_BRIMS)}, width >= {BRIM_WIDTH:g}); "
                   f"modelled brim grips {g:.0%} of its first-layer outline (needs {GRIP:.0%} within {LINE} mm)")
    return out
