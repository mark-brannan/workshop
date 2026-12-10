"""The probe seated in the holder, either face down on the square seat. Writes out/assembly.png and out/assembly_sections.png.

    uv run python projects/onefinity-probe-holder/assembly.py   (shop build runs it after the model; reads the holder STL)

Lip (raised L on the machined face) orange, pocket floor blue, the holder purple.
"""
import math
import re
import tempfile
from pathlib import Path

import matplotlib
import numpy as np
import pyvista as pv
import shapely
import shapely.ops
import trimesh

from shop import viewer
from shop.scad import OpenSCAD

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).parent
OUT = HERE / "out"
P = {k: float(v) for k, v in re.findall(r"^(\w+)\s*=\s*([-\d.]+)\s*;", (HERE / "model.scad").read_text(), re.M)}
T = math.radians(P["tilt"])
SLOT = P["probe_t"] + 2 * P["fit_t"]
Z_CUT = P["open_v"] * math.cos(T) - SLOT / 2 * math.sin(T)
HOLDER, PROBE, LIP, POCKET = "#b9a8e0", "#9aa3ad", "#ff9a3c", "#4f8fd6"


def world(u, v, w):
    """Probe frame (u across, v up the face, w through it, +w the support wall) to world, as placed() in model.scad."""
    y, z = -w, v
    return np.array((u, y * math.cos(T) - z * math.sin(T), y * math.sin(T) + z * math.cos(T) - Z_CUT))


def wdir(u, v, w):
    return world(u, v, w) - world(0, 0, 0)


TO_USER = wdir(0, 0, 1)  # square to the probe's faces, toward the support wall


def probe_mesh(face: str) -> trimesh.Trimesh:
    with tempfile.TemporaryDirectory() as d:
        stl = Path(d) / "probe.stl"
        OpenSCAD().run(HERE / "model.scad", stl, "-D", 'part="probe"', "-D", f'probe_face="{face}"')
        return trimesh.load(stl)


def probe_colours(m: trimesh.Trimesh, face: str):
    """Lip face orange, pocket floor blue: the machined face's two levels, on whichever side it faces."""
    c = np.tile(np.array(matplotlib.colors.to_rgb(PROBE)), (len(m.faces), 1))
    s = -1 if face == "flat" else 1  # the machined face looks toward the wall when flat face down
    w = (m.triangles_center - world(0, 0, 0)) @ TO_USER
    lip_w, pocket_w = (-P["probe_t"] / 2 + P["fit_t"], -P["probe_t"] / 2 + P["fit_t"] + P["pocket_d"]) if face == "flat" \
        else (SLOT / 2 + P["pocket_d"], SLOT / 2)
    for wv, colour in ((lip_w, LIP), (pocket_w, POCKET)):
        hit = (m.face_normals @ (s * TO_USER) > 0.99) & (np.abs(w - wv) < 0.05)
        c[hit] = matplotlib.colors.to_rgb(colour)
    return (c * 255).astype(np.uint8)


def pv_parts(m, colours):
    out = []
    for c in np.unique(colours, axis=0):
        sub = m.submesh([np.where((colours == c).all(axis=1))[0]], append=True)
        out.append((pv.wrap(sub), "#%02x%02x%02x" % tuple(c)))
    return out


def three_d(holder, probes, path):
    iso = (0.55, -1, 0.45)
    panels = [
        ("the holder: square seat, V arms, fins, wall plate", iso, None, 1.0, 1.0),
        ("flat face toward you: it rests on the square", iso, "flat", 1.0, 1.0),
        ("pocket face toward you: the square sits in the blue pocket,\nthe orange lip's legs over its upper edges", iso, "pocket", 1.0, 1.0),
        ("pocket face toward you, from the user square to the probe (holder see-through):\nthe square inside the pocket, clear of the lip", -TO_USER, "pocket", 1.0, 0.45),
    ]
    pv.OFF_SCREEN = True
    p = pv.Plotter(off_screen=True, shape=(2, 2), window_size=(1800, 1800), border=True)
    hm = pv.wrap(holder)
    for i, (label, vec, face, pop, hop) in enumerate(panels):
        p.subplot(i // 2, i % 2)
        p.set_background("#202326")
        if face:
            m = probes[face]
            for part, col in pv_parts(m, probe_colours(m, face)):
                p.add_mesh(part, color=col, opacity=pop)
        p.add_mesh(hm, color=HOLDER, opacity=hop)
        p.add_mesh(hm.extract_feature_edges(30), color="#111111", line_width=1.5, opacity=max(hop, 0.4))
        p.add_text(label, font_size=10, color="white")
        p.view_vector(tuple(vec), viewup=(0, 0, 1))
        p.reset_camera()
        if i == 3:
            p.enable_parallel_projection()
    p.screenshot(str(path))
    p.close()


def section(m):
    """Cut on the centre line (u = 0): 2D polygons in (x toward the user, y up the probe's face)."""
    o = world(0, 0, 0)
    segs = trimesh.intersections.mesh_plane(m, plane_normal=(1, 0, 0), plane_origin=o)
    if len(segs) == 0:
        return []
    xy = np.stack([(segs - o) @ TO_USER, (segs - o) @ wdir(0, 1, 0)], axis=-1).round(4)
    lines = shapely.ops.linemerge([shapely.LineString(seg) for seg in xy if np.linalg.norm(seg[1] - seg[0]) > 1e-6])
    polys = list(shapely.ops.polygonize(lines))
    return [pp for pp in polys if sum(q.contains(pp.representative_point()) for q in polys if q is not pp) % 2 == 0]


def sections(holder, probes, path):
    fig, axs = plt.subplots(1, 2, figsize=(14, 9), facecolor="#202326")
    for ax, face in zip(axs, ("flat", "pocket")):
        ax.set_facecolor("#202326")
        for poly in section(holder):
            ax.fill(*poly.exterior.xy, color=HOLDER, ec="white", lw=0.6)
        for poly in section(probes[face]):
            ax.fill(*poly.exterior.xy, color=PROBE, ec="white", lw=0.6, alpha=0.9)
        ax.set_title(f"{face} face toward the user (left), on the centre line", color="white", fontsize=11)
        ax.text(14, -14, "user side", color="white", fontsize=9)
        ax.text(-24, -14, "wall side", color="white", fontsize=9)
        ax.set_xlim(-28, 30)
        ax.invert_xaxis()
        ax.set_ylim(-18, 95)
        ax.set_aspect("equal")
        ax.tick_params(colors="#aaaaaa")
        ax.grid(color="#444444", lw=0.5)
        ax.set_xlabel("mm through the probe (toward the user)", color="#aaaaaa")
        ax.set_ylabel("mm up the face from the probe's point", color="#aaaaaa")
    fig.suptitle("Probe (grey) on the square seat (purple), cut on the centre line, square to the face", color="white")
    fig.tight_layout()
    fig.savefig(path, dpi=110, facecolor=fig.get_facecolor())
    plt.close(fig)


def main():
    holder = trimesh.load(OUT / "onefinity-probe-holder_scad.stl")
    probes = {f: probe_mesh(f) for f in ("flat", "pocket")}
    three_d(holder, probes, OUT / "assembly.png")
    sections(holder, probes, OUT / "assembly_sections.png")
    note = "probe: measured block; tick the orientation you want, shown / see-through per body"
    model = HERE / "model.scad"

    def rival(tilt):   # the same model at another lean, for comparison; the printed part is the first tab
        d = [f"tilt={tilt}"]
        return viewer.Scene(f"lean {tilt}° (rival)", [
            viewer.scad_body("holder", model, d, HOLDER),
            viewer.scad_body("probe, flat face toward you", model, d + ['part="probe"'], PROBE),
            viewer.Body(**{**vars(viewer.scad_body("probe, machined face toward you", model, d + ['part="probe"', 'probe_face="pocket"'], "#c7a27a")), "hidden": True}),
        ], note=note)

    viewer.write_viewer(OUT / "onefinity-probe-holder_3d.html", "onefinity probe holder", scenes=[
        viewer.Scene(f"lean {P['tilt']:g}° (the model)", [
            viewer.Body("holder", holder, HOLDER),
            # measured 63.5 x 63.5 x 18.8; tick one probe at a time
            viewer.Body("probe, flat face toward you", probes["flat"], PROBE),
            viewer.Body("probe, machined face toward you", probes["pocket"], "#c7a27a", hidden=True),
        ], note=note),
        rival(15),
    ])
    for f in ("assembly.png", "assembly_sections.png"):
        print(OUT / f)


if __name__ == "__main__":
    main()
