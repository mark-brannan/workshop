"""The PNGs of concepts.py: one sheet per concept, and the set side by side. Run through ``concepts.py pictures``."""
from __future__ import annotations

import numpy as np
import pyvista as pv
import trimesh

import concepts as K

BG = "#f4f5f6"
SOUND, WATER = "#c2187a", "#1f77d0"
# sound leaving (magenta) and water running off (blue), each start -> end in bulkhead coordinates (y, z), on the section
PATHS = {
    "A": ([((-26, 24), (-26, 46)), ((-42, 17), (-60, 24)), ((-30, 24), (-46, 42))], [((56, 3), (47, 14)), ((46, 18), (41, 34)), ((34, 31), (2, 31)), ((-8, 28), (-34, 28))]),
    "B": ([((-19, 19), (-42, 19)), ((-12, 35), (-22, 52)), ((-19, 27), (-37, 42))], [((56, 3), (47, 14)), ((45, 22), (32, 31)), ((24, 34), (4, 41)), ((-8, 41), (-34, 41))]),
    "C": ([((-4, 41), (-38, 41)), ((-16, 32), (-38, 30))], [((48, 10), (31, 16)), ((31, 26), (31, 44)), ((29, 51), (2, 51)), ((-4, 51), (-36, 51))]),
}


def to_pv(m: trimesh.Trimesh):
    return pv.wrap(m)


def lights(pl):
    for pos, k in (((-1, 1.5, 1.2), 0.8), ((1.5, -0.2, 0.4), 0.4), ((0, 0, 1), 0.25)):
        pl.renderer.add_light(pv.Light(position=pos, light_type="camera light", intensity=k))


def add(pl, m, color, opacity=1.0, edges=True):
    g = to_pv(m)
    pl.add_mesh(g, color=color, opacity=opacity, ambient=0.32, diffuse=0.72, specular=0.04)
    if edges:
        pl.add_mesh(g.extract_feature_edges(30), color="#222222", line_width=1.4, opacity=min(1, opacity + 0.2))


def scene(c: K.Concept, opened=False):
    """[(mesh in view coordinates, colour)]; opened: the cover (or front and cap) drawn off along the way it comes."""
    out = []
    lift = {"C": np.array((0, 0, 26.0))}.get(c.key, np.zeros(3))
    for q in c.parts:
        m = K.mesh(q.solid)
        m.apply_translation(c.off.get(q.name, (0, 0, 0)) if opened else (0, 0, 0))
        out.append((m, q.color))
    bz = K.mesh(c.buzzer * K.buzzer()).apply_translation(lift if opened else (0, 0, 0))
    out += [(bz, K.BUZZER), (K.mesh(K.board(c.board_y)), K.BOARD)]
    if not opened:
        out += [(K.mesh(s), K.METAL) for s in c.screws]
        out += [(K.tube(pts, r), col) for _, pts, r, col in c.wires]
    else:
        out += [(K.tube(pts, r), col) for n, pts, r, col in c.wires if not (c.key == "C" and n == "buzzer leads")]
    return [(K.hang(m), col) for m, col in out]


def today_scene():
    b, lid, bz = K.today()
    return [(K.hang(m), col) for m, col in ((b, K.ORANGE), (lid, K.GOLD), (bz, K.BUZZER))]


def bulkhead(half=False, x1=62):
    x0 = 0 if half else -62
    m = trimesh.creation.box((x1 - x0, 160, 4), trimesh.transformations.translation_matrix(((x1 + x0) / 2, 0, -2)))
    return K.hang(m)


def camera(pl, at, target, half):
    pl.camera.position, pl.camera.focal_point, pl.camera.up = at, target, (0, 0, 1)
    pl.enable_parallel_projection()
    pl.camera.parallel_scale = half


MID = (0, -18, 2)
FRONT = ((-150, -230, 105), MID)
BELOW = ((-130, -190, -170), MID)


def draw(pl, bits, look, half=82.0, x1=62):
    pl.set_background(BG)
    lights(pl)
    add(pl, bulkhead(x1=x1), "#c9d0d6")
    for m, col in bits:
        add(pl, m, col)
    camera(pl, *look, half)


def section(pl, bits, key, half=82.0):
    """The half at +X, cut on the centre line and seen square on, with the sound's and the water's way drawn in."""
    pl.set_background(BG)
    lights(pl)
    add(pl, bulkhead(half=True), "#c9d0d6")
    for m, col in bits:
        if m.bounds[1][0] <= 0.01:
            continue
        g = to_pv(m)
        if m.bounds[0][0] < 0:
            g = g.clip_closed_surface(normal=(1, 0, 0), origin=(0.01, 0, 0))
        if g.n_cells:
            pl.add_mesh(g, color=col, ambient=0.35, diffuse=0.7, specular=0.03)
            pl.add_mesh(g.clean().extract_feature_edges(30, boundary_edges=False, non_manifold_edges=False), color="#222222", line_width=1.4)
    for paths, col in zip(PATHS.get(key, ([], [])), (SOUND, WATER)):
        for (y0, z0), (y1, z1) in paths:
            a, b = np.array((-34.0, -z0, y0)), np.array((-34.0, -z1, y1))
            n = np.linalg.norm(b - a)
            pl.add_mesh(pv.Arrow(start=a, direction=b - a, scale=n, shaft_radius=0.8 / n, tip_radius=2.4 / n, tip_length=min(0.5, 6 / n)), color=col, ambient=0.7)
    camera(pl, (-300, -18, 2), MID, half)


def sheet(path, panels, shape, size=(760, 760)):
    pv.OFF_SCREEN = True
    pl = pv.Plotter(off_screen=True, shape=shape, window_size=(size[0] * shape[1], size[1] * shape[0]), border=True, border_color="#b8bec4", lighting="none")
    for i, (label, fn) in enumerate(panels):
        pl.subplot(i // shape[1], i % shape[1])
        fn(pl)
        pl.add_text(label, font_size=11, color="#1d2226", position="upper_left")
    pl.enable_anti_aliasing("ssaa", all_renderers=True)
    pl.screenshot(str(path))
    pl.close()
    print(path)


def main():
    cs = K.concepts()
    closed = {c.key: scene(c) for c in cs}
    old = today_scene()
    for c in cs:
        sheet(K.OUT / f"concept-{c.key.lower()}.png", [
            (f"{c.name}\nas mounted", lambda pl, c=c: draw(pl, closed[c.key], FRONT)),
            ("from below", lambda pl, c=c: draw(pl, closed[c.key], BELOW)),
            ("cut on the centre line: sound magenta, water blue", lambda pl, c=c: section(pl, closed[c.key], c.key)),
            ("opened; the base stays on the bulkhead", lambda pl, c=c: draw(pl, scene(c, opened=True), *(((( -110, -260, 90), (26, -18, 2)), 96, 102) if c.key != "C" else (FRONT, 96)))),
        ], (2, 2))
    sheet(K.OUT / "concepts.png",
          [*((c.name, lambda pl, c=c: draw(pl, closed[c.key], FRONT)) for c in cs), ("today's box", lambda pl: draw(pl, old, FRONT)),
           *(("sound magenta, water blue", lambda pl, c=c: section(pl, closed[c.key], c.key)) for c in cs), ("cut on the centre line", lambda pl: section(pl, old, ""))],
          (2, 4), (560, 620))


if __name__ == "__main__":
    main()
