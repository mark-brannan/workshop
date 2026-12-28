"""The alarm box as used: the rotatable views and the pictures of it mounted, cut open and going together.

Run by ``shop build`` after model.py; writes out/halmet-alarm-box_3d.html and _gauge_3d.html (generated, never
committed), and out/halmet-alarm-box_assembled.png, _cover-fit.png and _gauge.png.
"""
import numpy as np
import pyvista as pv
import trimesh
from build123d import Pos, Rot
from shop.viewer import STANDIN, Body, Scene, write_viewer

import model as M

p = M.p
ORANGE, GOLD, BOARD, BUZZER, METAL, BULKHEAD = "#e58a2b", "#f0c95a", "#2f7d4f", "#e8e8e8", "#8f969c", "#c9d0d6"
UPRIGHT = trimesh.transformations.rotation_matrix(np.pi / 2, (1, 0, 0))       # bulkhead coordinates to upright: out from it is -Y
BZ = p.bz_z
WIRES = {      # name: (points, radius, colour), a plausible run of each, not a measured one
    "boat 12 V": ([(-22, -45, 4), (-21.2, -25, 5), (p.cable_x[0], 0, p.cable_z), (-17.6, 12, 8.4), (-17, 20, 9), (-14, 24.5, 10.5), (-12, 18, 11), (-9, 11, 10.5)], 2.4, "#c0392b"),
    "signal": ([(-14.5, -45, 3), (-14, -25, 4), (p.cable_x[1], 0, p.cable_z), (-13.2, 9, 12.4), (-14.8, 20, 13.2), (-13, 36, 10), (-4, 38, 8)], 1.2, "#e6c229"),
    "buzzer leads": ([(0, -p.floor - 2.2, BZ - 14), (6, -p.floor - 3.6, 3.6), (13, -p.floor - 3.4, 4.8), (p.cable_x[2], 2, p.cable_z), (17, 15, 7.8), (14, 19, 9.4), (9, 11, 10.5)], 1.1, "#3a3a3a"),
}


def tube(pts, r):
    line = pv.Spline(np.array(pts, float), 60)
    m = line.tube(radius=r, n_sides=12, capping=True).triangulate()
    return trimesh.Trimesh(m.points, m.faces.reshape(-1, 4)[:, 1:])


def up(solid):
    m = solid.copy() if isinstance(solid, trimesh.Trimesh) else M.mesh(solid, 0.03, 0.12)
    return m.apply_transform(UPRIGHT)


def many(solids):
    return trimesh.util.concatenate([M.mesh(s, 0.03, 0.12) for s in solids])


BASE_S, COVER_S = M.base(), M.cover()
base, cover = up(BASE_S), up(COVER_S)
board, buzzer = up(M.board()), up(M.buzzer())
fixed_screws, cover_screw = up(many([*M.buzzer_screws(), *M.board_screws()])), up(M.cover_screw())
wires = {n: up(tube(pts, r)) for n, (pts, r, _) in WIRES.items()}
panel = up(trimesh.creation.box((130, 130, 5), trimesh.transformations.translation_matrix((0, 8, -2.5))))


def gauge_colours(names):
    return {n: GOLD if "cover" in n else ORANGE if n == "gauge-board-seat" else "#e0b37a" for n in names}


def view():
    looks = {"front": ((0, -15, 15), (0, -210, 15)), "from below": ((0, -15, 5), (70, -140, -120)), "side": ((0, -15, 15), (220, -15, 15))}
    inside = [Body("base", base, ORANGE), Body("buzzer (stand-in)", buzzer, BUZZER), Body("trigger board (stand-in)", board, BOARD),
              Body("screws", fixed_screws, METAL), *(Body(n, wires[n], c) for n, (_, _, c) in WIRES.items()), Body("bulkhead", panel, STANDIN)]
    b, c = (M.mesh(s) for s in M.row({"base": M.printed(BASE_S), "cover": M.printed(COVER_S, M.COVER_TURN)}))
    write_viewer(M.OUT / f"{M.NAME}_3d.html", "HALMET alarm box: sound out the bottom", scenes=[
        Scene("as mounted", [Body("cover", cover, GOLD), Body("cover screw", cover_screw, METAL), *inside], looks, "the buzzer hangs face down under the shelf"),
        Scene("cover off", inside, looks, "the base stays on the bulkhead"),
        Scene("as it prints", [Body("base", b, ORANGE), Body("cover", c, GOLD)], note="base back down, cover front down"),
    ])
    g = M.gauges(BASE_S, COVER_S)
    col = gauge_colours(g)
    write_viewer(M.OUT / f"{M.NAME}_gauge_3d.html", "HALMET alarm box: fit gauge", scenes=[
        Scene("shelf and hook, as they fit", [Body(n, up(g[n][0]), col[n]) for n in ("gauge-shelf", "gauge-cover-hook")], looks),
        Scene("as it prints", [Body(s.label, M.mesh(s), col[s.label]) for s in M.row({n: M.printed(s, t) for n, (s, t) in g.items()})]),
    ])


# ---------------------------------------------------------------- pictures
def plotter(shape, size):
    pv.OFF_SCREEN = True
    return pv.Plotter(off_screen=True, shape=shape, window_size=size, border=True, border_color="#b8bec4", lighting="none")


def scene(pl, bits, eye, at, half, label, cut_x=None):
    """``cut_x``: keep only what lies past that x, capped, and look at the cut square on."""
    pl.set_background("#f4f5f6")
    for pos, k in (((-1, 1.5, 1.2), 0.8), ((1.5, -0.2, 0.4), 0.4), ((0, 0, 1), 0.25)):
        pl.renderer.add_light(pv.Light(position=pos, light_type="camera light", intensity=k))
    for m, c in bits:
        g = pv.wrap(m)
        if cut_x is not None:
            if m.bounds[1][0] <= cut_x + 0.01:
                continue
            if m.bounds[0][0] < cut_x:
                g = g.clip_closed_surface(normal=(1, 0, 0), origin=(cut_x + 0.01, 0, 0))
        pl.add_mesh(g, color=c, ambient=0.33, diffuse=0.72, specular=0.04)
        pl.add_mesh(g.clean().extract_feature_edges(30, boundary_edges=False, non_manifold_edges=False), color="#222222", line_width=1.4)
    pl.camera.position, pl.camera.focal_point, pl.camera.up = eye, at, (0, 0, 1)
    pl.enable_parallel_projection()
    pl.camera.parallel_scale = half
    pl.add_text(label, font_size=11, color="#1d2226", position="upper_left")


def words(pl, notes):
    pts = np.array([q for q, _ in notes], float)
    pl.add_point_labels(pts, [t for _, t in notes], font_size=18, text_color="#1d2226", shape_color="#ffffff", shape_opacity=0.85,
                        always_visible=True, show_points=False)


def shot(pl, name):
    pl.enable_anti_aliasing("ssaa", all_renderers=True)
    pl.screenshot(str(M.OUT / name))
    pl.close()


CLOSED = [(base, ORANGE), (cover, GOLD), (cover_screw, METAL), (board, BOARD), (buzzer, BUZZER), (fixed_screws, METAL),
          *((wires[n], c) for n, (_, _, c) in WIRES.items())]
OPEN = [q for q in CLOSED if q[0] is not cover and q[0] is not cover_screw]
MID = (0, -18, 10)


def assembled():
    pl = plotter((2, 2), (1500, 1400))
    pl.subplot(0, 0)
    scene(pl, [*CLOSED, (panel, BULKHEAD)], (-150, -230, 105), MID, 62, "as mounted")
    pl.subplot(0, 1)
    scene(pl, [*CLOSED, (panel, BULKHEAD)], (-110, -200, -170), MID, 62, "from below: the buzzer hangs in the open")
    pl.subplot(1, 0)
    scene(pl, [*CLOSED, (panel, BULKHEAD)], (-300, *MID[1:]), MID, 50, "cut on the centre line", cut_x=0)
    pl.subplot(1, 1)
    scene(pl, [*OPEN, (panel, BULKHEAD)], (-90, -260, 90), MID, 55, "cover off: the base stays on the bulkhead")
    shot(pl, f"{M.NAME}_assembled.png")


def cover_fit():
    """How the cover goes on, cut through its hook, and the cover beside the base with the ways up and out named."""
    tilted = up(Pos(0, 1.5 + 1, 33.6 + 1) * Rot(20, 0, 0) * Pos(0, -1.5, -33.6) * COVER_S)
    out = np.array(M.SCREW) * 45
    away, away_screw = up(Pos(*out) * COVER_S), up(Pos(*(out * 1.45)) * M.cover_screw())
    pl = plotter((1, 3), (2100, 760))
    still = [(base, ORANGE), (board, BOARD), (buzzer, BUZZER)]
    pl.subplot(0, 0)
    scene(pl, [*still, (away, GOLD), (away_screw, METAL)], (-170, -200, 90), (0, -38, 18), 62, "the way round: roof up, screw to the right")
    words(pl, [((0, -5, 56), "TOP"), ((-28, -1, 5), "BACK, to the bulkhead"), ((0, -92, 22), "FRONT")])
    pl.subplot(0, 1)
    scene(pl, [*still, (tilted, GOLD)], (-300, -25, 18), (0, -25, 18), 46, "1  hook it over the shelf's front edge, top leaning out", cut_x=5)
    pl.subplot(0, 2)
    scene(pl, [*still, (cover, GOLD)], (-300, -25, 18), (0, -25, 18), 46, "2  tilt it home; one M3 screw holds it", cut_x=5)
    shot(pl, f"{M.NAME}_cover-fit.png")


def gauge():
    g = M.gauges(BASE_S, COVER_S)
    col = gauge_colours(g)
    pl = plotter((1, 2), (1700, 700))
    pl.subplot(0, 0)
    scene(pl, [(up(g[n][0]), col[n]) for n in ("gauge-shelf", "gauge-cover-hook")], (-120, -190, 170), (0, -18, 4), 34, "as they fit: the shelf, and the cover's half of the hook")
    pl.subplot(0, 1)
    plate = [(M.mesh(s), col[s.label]) for s in M.row({n: M.printed(s, t) for n, (s, t) in g.items()})]
    scene(pl, plate, (60, -200, 230), (96, 15, 8), 84, "as it prints: board seat, shelf, cover's hook, post, cover round its screw")
    shot(pl, f"{M.NAME}_gauge.png")


if __name__ == "__main__":
    view()
    assembled()
    cover_fit()
    gauge()
