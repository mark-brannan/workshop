"""The sliver checks: a hairline wall, a fin, a near slot or step, a hair-short edge and a chopped stub are each
found where they are; a plain block is quiet; a place prints only where two checks agree. The wiper mount and its
brush holder, rendered fresh, have their cleat and screw-mouth slivers printed."""

from pathlib import Path

import numpy as np
import shapely
import trimesh
from shapely.geometry import Polygon, box

from shop import slivers


def prism(poly, h: float, plane: str = "xy") -> trimesh.Trimesh:
    """A closed solid: ``poly`` drawn in ``plane`` (its first letter the polygon's x) and stood ``h`` along the third axis."""
    poly = shapely.orient_polygons(poly)
    tris = [np.array(t.exterior.coords)[:3] for t in shapely.constrained_delaunay_triangles(poly).geoms]
    faces = []
    for t in tris:
        faces += [np.c_[t, np.zeros(3)], np.c_[t[::-1], np.full(3, h)]]
    for ring in [poly.exterior, *poly.interiors]:
        c = np.array(ring.coords)
        for p, q in zip(c[:-1], c[1:]):
            faces += [np.array([[*p, 0], [*q, h], [*q, 0]]), np.array([[*p, 0], [*p, h], [*q, h]])]
    m = trimesh.Trimesh(**trimesh.triangles.to_kwargs(np.array(faces)))
    m.merge_vertices()
    axes = {"xy": [0, 1, 2], "xz": [0, 2, 1], "yz": [2, 0, 1]}[plane]   # where the polygon's x, y and the height go
    v = np.empty_like(m.vertices)
    v[:, axes] = m.vertices
    m.vertices = v
    m.fix_normals()
    return m


def kinds(mesh):
    return {f["kind"] for f in slivers.findings(mesh)}


def one(mesh, kind):
    (f,) = [f for f in slivers.findings(mesh) if f["kind"] == kind]
    return f


BLOCK = box(0, 0, 20, 10)


def test_plain_block_is_quiet():
    m = prism(BLOCK, 8)
    assert slivers.findings(m) == [] and slivers.lines(slivers.findings(m)) == []


def test_fin_under_two_lines_is_thin_but_alone_prints_nothing():
    m = prism(BLOCK.union(box(20, 4.8, 22, 5.2)), 2)
    f = one(m, "thin")
    assert abs(f["size"] - 0.4) < 0.05 and abs(f["at"][0] - 21) < 1
    assert slivers.lines(slivers.findings(m)) == []           # one check alone: counted only where others agree


def test_long_drawn_edge_is_not_thin():
    """A strip thinner than two lines but longer than LONG runs along a drawn edge, as a 45° crest seen in slices does."""
    assert "thin" not in kinds(prism(BLOCK.union(box(20, 0, 20.4, 10)), 2))


def test_hairline_wall_left_by_a_pocket_is_thin_and_a_wall_and_prints():
    m = prism(BLOCK.difference(box(5, 0.1, 7, 8)), 4)         # the pocket stops 0.1 short of the face
    assert abs(one(m, "wall")["size"] - 0.1) < 0.01
    assert abs(one(m, "thin")["size"] - 0.1) < 0.02
    (w, *rest) = slivers.lines(slivers.findings(m))
    assert w.startswith("sliver near x ") and "wall 0.100" in w and "0.10 mm thin" in w
    assert abs(float(w.split("near x ")[1].split()[0]) - 6) < 1.1


def test_slot_a_tenth_wide_is_close_faces():
    f = one(prism(BLOCK.difference(box(5, 3, 5.1, 10)), 6), "slot")
    assert abs(f["size"] - 0.1) < 0.01 and abs(f["at"][0] - 5.05) < 0.01


def test_drawn_clearance_is_not_close_faces():
    assert "slot" not in kinds(prism(BLOCK.difference(box(5, 3, 5.2, 10)), 6))


def test_step_a_tenth_high_is_close_faces():
    profile = Polygon([(0, 0), (20, 0), (20, 5.1), (10, 5.1), (10, 5), (0, 5)])
    f = one(prism(profile, 10, "xz"), "step")
    assert abs(f["size"] - 0.1) < 0.01 and abs(f["at"][0] - 10) < 1 and abs(f["at"][2] - 5.05) < 0.01


def test_hair_jog_is_a_tiny_edge():
    profile = Polygon([(0, 0), (20, 0), (20, 10), (10, 10), (10, 10.01), (0, 10.01)])
    edges = [f for f in slivers.findings(prism(profile, 5)) if f["kind"] == "edge"]
    assert edges and all(abs(f["size"] - 0.01) < 1e-6 and abs(f["at"][0] - 10) < 1e-6 for f in edges)


def test_tooth_hanging_from_an_arm_is_a_chip_and_thin():
    """In the slice across z through the tooth, it is a 0.3 mm² island beside the 20 mm² block."""
    profile = Polygon([(0, 0), (20, 0), (20, 8), (24, 8), (24, 7.7), (24.3, 7.7), (24.3, 8), (25, 8), (25, 10), (0, 10)])
    m = prism(profile, 1, "xz")
    chip = one(m, "chip")
    assert abs(chip["size"] - 0.3) < 0.02 and abs(chip["at"][0] - 24.15) < 0.2 and chip["axis"] == 2
    assert slivers.lines(slivers.findings(m))[0].startswith("sliver near x 24")


def test_warnings_read_an_stl(tmp_path):
    p = tmp_path / "pocket.stl"
    prism(BLOCK.difference(box(5, 0.1, 7, 8)), 4).export(p)
    assert slivers.warnings(p)[0].startswith("sliver near x ")


def test_an_odd_mesh_costs_one_line_not_the_build(tmp_path, monkeypatch):
    p = tmp_path / "pocket.stl"
    prism(BLOCK.difference(box(5, 0.1, 7, 8)), 4).export(p)

    def broken(mesh):
        raise shapely.errors.GEOSException("TopologyException: side location conflict")
    monkeypatch.setattr(slivers, "findings", broken)
    assert slivers.warnings(p) == ["sliver check skipped: GEOSException: TopologyException: side location conflict"]


# The k2-nozzle-wiper bare mount and brush holder as of d936aa0 (2026-12-08), the design the owner flagged: rendered once and
# kept, so the check is held to the defects it must catch after the live model is redrawn.
FIXTURES = Path(__file__).resolve().parent / "fixtures"


def _render(piece: str, out: Path) -> trimesh.Trimesh:
    return trimesh.load(FIXTURES / f"wiper-bare-d936aa0-{piece}.stl")


def _line_near(lines, x, y, z):
    """The printed place whose spot is within PLACE of (x, y, z): a place is named by its worst finding, any of
    the findings gathered within PLACE, so the spot printed may sit that far from the defect it names."""
    def at(line):
        return np.array([float(line.split(k)[1].split()[0].rstrip(",")) for k in ("near x ", " y ", " z ")])
    return next((w for w in lines if w.startswith("sliver") and np.linalg.norm(at(w) - (x, y, z)) < slivers.PLACE), None)


def _printed_near(lines, x, y, z):
    return _line_near(lines, x, y, z) is not None


def test_wiper_mount_cleat_and_screw_slivers_are_printed(tmp_path):
    lines = slivers.lines(slivers.findings(_render("mount", tmp_path)))
    # where the bristle gap's edges (Y 5.5, 14.5) and the driver bores (Y 5.2, 15.2) cut the cleat a hair apart
    assert _printed_near(lines, 2.0, 5.5, -5.3)
    assert _printed_near(lines, 3.0, 14.5, -5.4)
    # the cleat foot's lip over a countersink mouth (its mirror at Y 18 is the "more alike")
    assert "(and 1 more alike)" in (_line_near(lines, 2.0, 2.0, -7.1) or "")


def test_wiper_brush_holder_screw_slivers_are_printed(tmp_path):
    lines = slivers.lines(slivers.findings(_render("brush", tmp_path)))
    assert _printed_near(lines, 2.2, 2.6, -8.8)
