"""Three ways to give the filament tube a wide bend into the K2 Plus extruder without raising the lid. A picture for a
decision, not parts to print: the printer's numbers are pencil, listed in README.md with their sources.

Frame: origin at the mouth of the stock push-fit fitting on the extruder. x to the right seen from the front,
y to the back, z up. The tube comes in from the chain, on the left. Turned, never mirrored.
Run: uv run python projects/k2-toolhead-tube-arc/concepts.py
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import trimesh
from shapely.geometry import Polygon

from bend import CHAIN_Z, FITTING_H, LID_AIR, MOUTH_STRAIGHT, ROOF, SEAT_STRAIGHT, TUBE_D, free_tube, guided_radius, stretch
from shop.viewer import STANDIN, Body, Scene, write_viewer

HERE = Path(__file__).parent
COVER = HERE.parent / "k2-chain-cover" / "ref_cable_chain_cap_v05.stl"   # Robertoooo, Printables 1211984, CC BY 4.0

HEADROOM = 40.0      # pencil, a guess: fitting mouth to the lid's underside. The one number the choice turns on
COVER_TOP = 20.0     # pencil: the chain cover's top above the fitting's mouth, from Creality's photo and the cover's mesh
RING = (-18.0, 14.3)  # the published cover's tube ring, in its own mesh: it stands over the fitting
BODY_Y = 18.0        # the cover's box starts here; the ring's tab, in front of it, is cut off
CLIP_X = -90.0       # pencil: the last clip on the chain, as in Creality's photo
FREE_LEN, LONG_LEN = 115.0, 125.0
RIB_Y = 4.5          # the guide is 9 deep, the tube in its middle
SLOT = 4.4           # the published cover's ring is 4.8, makers found 4.4 tight on the other add-on: pencil

GUIDE, TUBE, METAL = "#e08a3c", "#3b82d6", "#b9bdc2"


def box(x0, x1, y0, y1, z0, z1):
    return trimesh.creation.box(bounds=((x0, y0, z0), (x1, y1, z1)))


def cyl(x, y, z0, z1, d):
    return trimesh.creation.cylinder(radius=d / 2, height=z1 - z0, sections=48).apply_translation((x, y, (z0 + z1) / 2))


def cover(cut_tab: bool):
    m = trimesh.load(COVER, force="mesh")
    turn = np.array([[0, 1, 0, -RING[1]], [1, 0, 0, -RING[0]], [0, 0, -1, COVER_TOP], [0, 0, 0, 1.0]])
    assert np.isclose(np.linalg.det(turn[:3, :3]), 1), "mirrored"
    m.apply_transform(turn)
    if not cut_tab:
        return m
    # the tab goes, the chain's pin eye (left of x -9.5) stays
    return trimesh.boolean.difference([m, box(-9.5, 20, -20, BODY_Y, -20, 40)])


def guide_path(sunk: bool, headroom=HEADROOM):
    """The tube's centre from the inlet, up, round the quarter circle and down to the chain: points (x, z), and the radius."""
    r = guided_radius(headroom, sunk)
    foot = -FITTING_H if sunk else 0.0
    z0 = foot + (SEAT_STRAIGHT if sunk else MOUTH_STRAIGHT)
    a = np.linspace(0, np.pi / 2, 40)
    arc = np.column_stack([-r + r * np.cos(a), z0 + r * np.sin(a)])
    # two equal arcs, there and back, from level at the guide's end to level on the chain
    (x1, z1), drop = arc[-1], arc[-1][1] - CHAIN_Z
    if drop <= 0:
        raise ValueError(f"headroom {headroom} is too small: the arch would end at or below the chain")
    run = x1 - CLIP_X
    s = (run ** 2 + drop ** 2) / (4 * drop)
    b = np.linspace(0, np.arcsin(run / (2 * s)), 20)
    down = np.column_stack([x1 - s * np.sin(b), z1 - s * (1 - np.cos(b))])
    back = np.column_stack([CLIP_X + s * np.sin(b), CHAIN_Z + s * (1 - np.cos(b))])[::-1]
    return np.vstack([[(0, foot)], arc, down[1:], back[1:]]), arc, r, s


def tube(pts, d=TUBE_D):
    p = np.column_stack([pts[:, 0], np.zeros(len(pts)), pts[:, 1]])
    p = np.vstack([p, p[-1] + (-60, 0, 0)])
    p = p[np.r_[True, np.linalg.norm(np.diff(p, axis=0), axis=1) > 1e-4]]
    return trimesh.creation.sweep_polygon(Polygon([(d / 2 * np.cos(t), d / 2 * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 20, endpoint=False)]), p)


def extrude(poly, y0, y1):
    """A side-view outline (x, z), from y0 to y1."""
    m = trimesh.creation.extrude_polygon(poly, y1 - y0)
    return m.apply_transform(np.array([[1, 0, 0, 0], [0, 0, -1, y1], [0, 1, 0, 0], [0, 0, 0, 1.0]]))


def band(arc, inner, outer):
    """The outline between two offsets of the arc, toward and away from its centre."""
    c = np.array([arc[-1][0], arc[0][1]])
    n = (arc - c) / np.linalg.norm(arc - c, axis=1)[:, None]
    return Polygon(np.vstack([arc + n * outer, (arc - n * inner)[::-1]]))


def guide(sunk: bool, headroom=HEADROOM):
    """The chain cover with the guide in place of its ring: a rib along the quarter circle, slotted from the front."""
    _, arc, _, _ = guide_path(sunk, headroom)
    out = TUBE_D / 2 + ROOF
    rib = extrude(band(arc, 6.0, out), -RIB_Y, RIB_Y)
    slot = extrude(band(arc, SLOT / 2, SLOT / 2), -RIB_Y - 1, SLOT / 2)
    mouth = extrude(Polygon([(-SLOT / 2, arc[0][1] - 12), (SLOT / 2, arc[0][1] - 12), (SLOT / 2, arc[0][1] + .1), (-SLOT / 2, arc[0][1] + .1)]), -RIB_Y - 1, SLOT / 2)
    arm = box(-8, out - .5, RIB_Y - 1, BODY_Y + 2, 8, COVER_TOP)
    solid = [cover(cut_tab=True), rib, arm]
    if sunk:
        solid.append(cyl(0, 0, -FITTING_H, arc[0][1] + .5, 11))
    m = trimesh.boolean.union(solid)
    return trimesh.boolean.difference([m, slot, mouth])


def extruder(fitting: bool):
    e = trimesh.boolean.difference([box(-20, 20, -14, 14, -48, -5), cyl(0, 0, -FITTING_H, 0, 11.6), cyl(0, 0, -49, 0, 2.2)])
    if fitting:
        f = trimesh.boolean.difference([cyl(0, 0, -FITTING_H, 0, 10), cyl(0, 0, -FITTING_H - 1, 1, 4.2)])
        return e, f
    return e, None


def chain():
    """Links from the cover's pin eye, left and a little forward, as in Creality's photo; the clip stands on the tube's line."""
    links, top = [], CHAIN_Z - TUBE_D / 2
    s = np.linspace(0, 1, 8)
    pts = np.column_stack([-17 - 118 * s, 22 * (1 - s) ** 2])
    for p, q in zip(pts[:-1], pts[1:]):
        d = q - p
        b = box(-np.hypot(*d) / 2 + .6, np.hypot(*d) / 2 - .6, -7, 7, top - 14, top)
        b.apply_transform(trimesh.transformations.rotation_matrix(np.arctan2(d[1], d[0]), (0, 0, 1)))
        links.append(b.apply_translation((*(p + q) / 2, 0)))
    return trimesh.util.concatenate(links)


def clip():
    """A bridge over the tube with room to slide: 5 wide inside, so it cannot pinch."""
    return trimesh.boolean.difference([box(CLIP_X - 4, CLIP_X + 4, -9, 9, CHAIN_Z - 2, CHAIN_Z + 5), box(CLIP_X - 5, CLIP_X + 5, -2.5, 2.5, CHAIN_Z - 3, CHAIN_Z + 3)])


def settled(length):
    """Concept C's tube at rest: its points and tightest radius."""
    pts, r = free_tube(HEADROOM, CLIP_X, length)
    if pts is None:
        raise ValueError(f"no resting shape found for a tube {length} long under {HEADROOM} of headroom")
    return pts, r


def concepts():
    """name -> dict(points, radius, printed part or None, bodies)."""
    lid = box(-150, 45, -30, 65, HEADROOM, HEADROOM + 3)
    ch, cl = chain(), clip()
    out = {}
    for key, title in (("A", "A, arch"), ("B", "B, sunk arch"), ("C", "C, set length")):
        if key == "C":
            pts, r = settled(FREE_LEN)
            part, arc = None, None
        else:
            pts, arc, r, _ = guide_path(key == "B")
            part = guide(key == "B")
        e, f = extruder(fitting=key != "B")
        bodies = [Body("extruder (printer's, a plain block)", e, STANDIN), Body("cable chain (printer's)", ch, "#4a4f55"),
                  Body("lid (printer's)", lid, "#9cc7e6", extra={"faint": True})]
        if f is not None:
            bodies.append(Body("push-fit fitting (printer's)", f, METAL))
        bodies.append(Body("guide, in one piece with the chain cover" if part is not None else "chain cover (stock, drawn from the published one)",
                           part if part is not None else cover(cut_tab=True), GUIDE if part is not None else STANDIN))
        bodies.append(Body("loose clip on the chain", cl, GUIDE))
        bodies.append(Body("filament tube, 4 mm", tube(pts), TUBE))
        out[key] = dict(title=title, points=pts, arc=arc, radius=r, part=part, bodies=bodies)
    return out


VIEWS = {"front, left": ((-35, 5, 8), (-190, -260, 130)), "square on": ((-40, 5, 5), (-40, -330, 5)), "from above": ((-40, 15, 10), (-41, -30, 330))}


def shot(bodies):
    import pyvista as pv
    pl = pv.Plotter(off_screen=True, window_size=(1100, 800))
    pl.set_background("white")
    for b in bodies:
        g = pv.wrap(b.mesh)
        faint = b.extra.get("faint")
        pl.add_mesh(g, color=b.color, opacity=0.18 if faint else 1.0, ambient=0.3, diffuse=0.7)
        pl.add_mesh(g.extract_feature_edges(35), color="#333333", line_width=1.3, opacity=0.4 if faint else 1.0)
    pl.camera_position = [(-150, -250, 120), (-38, 8, 2), (0, 0, 1)]
    pl.enable_parallel_projection()
    pl.camera.parallel_scale = 58
    img = pl.screenshot(return_img=True)
    pl.close()
    return img


def side_view(ax, key, c):
    ax.axhspan(HEADROOM, HEADROOM + 3, color="#9cc7e6")
    ax.text(-99, HEADROOM + 4.2, "lid", fontsize=10, color="#3a6b8f")
    ax.fill([-20, 20, 20, -20], [-26, -26, -5, -5], color="#c3c7cc")
    ax.text(18, -24, "extruder", ha="right", fontsize=10, color="#444444")
    ax.fill([-100, -24, -24, -100], [3, 3, 17, 17], color="#6d737a")
    ax.text(-97, 5, "chain", fontsize=10, color="white")
    ax.fill([CLIP_X - 4, CLIP_X + 4, CLIP_X + 4, CLIP_X - 4], [17, 17, 24, 24], color=GUIDE)
    if key == "B":
        ax.fill([-5.8, 5.8, 5.8, -5.8], [-10, -10, -5, -5], color="white")
    else:
        ax.fill([-5, 5, 5, -5], [-10, -10, 0, 0], color="#8d9299")
    if c["arc"] is not None:
        ax.fill(*band(c["arc"], 6.0, TUBE_D / 2 + ROOF).exterior.xy, color=GUIDE)
        if key == "B":
            ax.fill([-5.5, 5.5, 5.5, -5.5], [-10, -10, -7.5, -7.5], color=GUIDE)
        cx, cz = c["arc"][-1][0], c["arc"][0][1]
        px, pz = c["arc"][20]
        ax.annotate("", (px, pz), (cx, cz), arrowprops=dict(arrowstyle="->", color="#222222"))
        ax.text(cx - 1, cz - 11, f"radius {c['radius']:.1f}\nstretch {stretch(c['radius']):.1f}%", fontsize=13, weight="bold", va="center", ha="right")
    else:
        long, r_long = settled(LONG_LEN)
        ax.plot(*long.T, color="#c0392b", lw=3, ls=(0, (2, 1.2)))
        ax.text(-62, -13, f"cut right: radius {c['radius']:.0f}, stretch {stretch(c['radius']):.1f}%", fontsize=13, weight="bold", color=TUBE, ha="center")
        ax.text(-62, -20, f"10 mm too long: {r_long:.0f}, stretch {stretch(r_long):.1f}%", fontsize=13, weight="bold", color="#c0392b", ha="center")
    ax.plot(*np.vstack([c["points"], (-100, CHAIN_Z)]).T, color=TUBE, lw=5, solid_capstyle="butt")
    ax.set(xlim=(-100, 22), ylim=(-26, 50), aspect="equal")
    ax.axis("off")


def picture(cs, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    heads = {"A": "A, arch\nguide on the chain cover; fitting stays", "B": "B, sunk arch\nthe same guide, set into a spare extruder cover",
             "C": "C, set length\nno guide; cut length and loose clips"}
    fig, axes = plt.subplots(2, 3, figsize=(17, 10), height_ratios=(1.15, 1), layout="constrained")
    for i, (k, c) in enumerate(cs.items()):
        axes[0, i].imshow(shot(c["bodies"]))
        axes[0, i].axis("off")
        axes[0, i].set_title(heads[k], fontsize=15)
        side_view(axes[1, i], k, c)
    fig.suptitle(f"Drawn with {HEADROOM:.0f} mm from the fitting to the lid: a guess, not a reading. Stretch: the filament's outer skin at the tightest bend", fontsize=13, color="#444444")
    fig.savefig(out, dpi=100)


def check(cs):
    """What the README says of the drawing, held each time it is drawn. Not a test file: CI expects a built model beside one."""
    long = settled(LONG_LEN)[1]
    assert long < cs["C"]["radius"], "a tube cut too long should bend tighter"
    for got, quoted in ((cs["A"]["radius"], 28.5), (cs["B"]["radius"], 41.5), (cs["C"]["radius"], 26.7), (long, 12.2), (guided_radius(53), 41.5)):
        assert abs(got - quoted) < 0.1, f"README quotes a radius of {quoted}, drawn {got:.2f}"
    for k in "AB":
        g = cs[k]["part"]
        assert g.is_watertight and g.body_count == 1, f"{k} is not one closed solid"
        assert abs(g.bounds[1][2] - (HEADROOM - LID_AIR)) < 0.1, f"{k} does not stop {LID_AIR} under the lid"


def main():
    cs = concepts()
    check(cs)
    scenes = [Scene(c["title"], c["bodies"], VIEWS, f"tightest bend {c['radius']:.0f} mm, with {HEADROOM:.0f} mm of headroom guessed", "front, left")
              for c in cs.values()]
    print(write_viewer(HERE / "out" / f"{HERE.name}_3d.html", "Tube into the K2 Plus toolhead: three concepts", scenes=scenes))
    picture(cs, HERE / "out" / "concepts.png")
    for k, c in cs.items():
        print(k, f"radius {c['radius']:.1f}", "" if c["part"] is None else f"{c['part'].volume / 1000:.1f} cm3, top {c['part'].bounds[1][2]:.1f}, "
              f"{HEADROOM - c['part'].bounds[1][2]:.1f} under the lid, closed {c['part'].is_watertight}, bodies {c['part'].body_count}")


if __name__ == "__main__":
    main()
