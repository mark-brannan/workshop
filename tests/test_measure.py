"""``shop measure``: a plate with known holes is read back to the hundredth, along each axis; sizes of real third-party
meshes are checked when their files are on this box (SHOP_MEASURE_DIR, one file per model), else skipped."""

import os
from pathlib import Path

import numpy as np
import pytest
import shapely
import trimesh
from shapely.geometry import Point, box

from shop import cli, measure

FIXTURES = Path(__file__).parent / "fixtures"


def prism(poly, h: float) -> trimesh.Trimesh:
    """A closed solid: ``poly`` (holes allowed) in xy, stood ``h`` up z."""
    poly = shapely.orient_polygons(poly)
    faces = []
    for t in shapely.constrained_delaunay_triangles(poly).geoms:
        t = np.array(t.exterior.coords)[:3]
        faces += [np.c_[t, np.zeros(3)], np.c_[t[::-1], np.full(3, h)]]
    for ring in [poly.exterior, *poly.interiors]:
        c = np.array(ring.coords)
        for p, q in zip(c[:-1], c[1:]):
            faces += [np.array([[*p, 0], [*q, h], [*q, 0]]), np.array([[*p, 0], [*p, h], [*q, h]])]
    m = trimesh.Trimesh(**trimesh.triangles.to_kwargs(np.array(faces)))
    m.merge_vertices()
    m.fix_normals()
    return m


def plate() -> trimesh.Trimesh:
    """47.8 x 39.8 x 6, two d3.6 holes 20 apart and a 6 x 2 slot."""
    slot = box(33, 28, 39, 30)
    p = box(0, 0, 47.8, 39.8).difference(Point(10, 10).buffer(1.8, 64)).difference(Point(30, 10).buffer(1.8, 64)).difference(slot)
    return prism(p, 6)


def test_bounding_box():
    b = measure.bbox(plate())
    assert np.allclose(b["size"], [47.8, 39.8, 6], atol=1e-6)
    assert b["watertight"] and b["volume"] == pytest.approx(plate().volume)


def test_section_regions_and_holes():
    (r,) = measure.cut(plate(), "z", 3)
    assert r["size"] == pytest.approx((47.8, 39.8))
    assert len(r["holes"]) == 3
    assert sum(h["round"] for h in r["holes"]) == 2


def test_section_along_y_is_a_slab_with_the_holes_cut():
    # y = 10 passes through both round holes' centres: three regions' worth of material in x
    regions = measure.cut(plate(), "y", 10)
    assert len(regions) == 3
    assert sorted(round(r["size"][0], 1) for r in regions) == [8.2, 16.0, 16.4]
    assert sum(r["size"][0] for r in regions) == pytest.approx(47.8 - 2 * 3.6, abs=0.05)


def test_holes_centres_diameters_and_distance():
    found = measure.holes(plate(), "z")
    round_ = [h for h in found if h["round"]]
    assert len(round_) == 2
    for h in round_:
        assert h["diameter"] == pytest.approx(3.6, abs=0.02)
    assert sorted(round(h["centre"][0], 2) for h in round_) == [10.0, 30.0]
    (slot,) = [h for h in found if not h["round"]]
    assert slot["across"] == pytest.approx((6, 2), abs=0.01)
    text = measure.table(plate(), [], [("z", None)], [])
    assert "hole d3.60" in text and "20.00 between centres" in text and "slot 6.00 x 2.00" in text


def test_between_faces():
    g = measure.between(plate(), "z", 0.2, 5.8)
    assert g["distance"] == pytest.approx(6)


def test_table_prints_the_box():
    text = measure.table(plate(), [("z", 3)], [], [("z", 0, 6)])
    assert "bounding box 47.80 x 39.80 x 6.00" in text
    assert "section z = 3: 1 region(s)" in text
    assert "z: face at 0.00 to face at 6.00: 6.00" in text


def test_cli_reads_a_file(tmp_path, capsys):
    f = tmp_path / "plate.stl"
    plate().export(f)
    assert cli.main(["measure", str(f), "--holes", "z"]) == 0
    out = capsys.readouterr().out
    assert "bounding box 47.80 x 39.80 x 6.00" in out and "holes along z: 3" in out


def test_cli_bad_flags(tmp_path, capsys):
    f = tmp_path / "plate.stl"
    plate().export(f)
    assert cli.main(["measure", str(f), "--bogus", "x"]) == 2
    assert cli.main(["measure", str(tmp_path / "missing.stl")]) == 2
    assert cli.main(["measure"]) == 2


def test_a_committed_real_mesh_measures_like_trimesh():
    f = FIXTURES / "wiper-bare-d936aa0-mount.stl"
    assert np.allclose(measure.bbox(measure.load(f))["size"], trimesh.load(f).extents)


def _source(name: str) -> Path:
    # The three tests below are the card's done-when, written before any file could be fetched: which feature
    # carries each number is a guess, so a failure with a real file may be the guess, not the tool.
    d = os.environ.get("SHOP_MEASURE_DIR")
    f = Path(d) / name if d else None
    if not f or not f.exists():
        pytest.skip(f"{name} is not on this box (set SHOP_MEASURE_DIR to a folder holding it)")
    return f


def test_printables_1413532_waste_chute():
    """Waste chute replacement, CC0: its tail's section is 47.8 x 39.8."""
    m = measure.load(_source("waste-chute-exit.stl"))
    sizes = [tuple(sorted(round(v, 1) for v in r["size"])) for ax in "xyz"
             for h in np.linspace(*m.bounds[:, "xyz".index(ax)], 12)[1:-1] for r in measure.cut(m, ax, float(h))]
    assert (39.8, 47.8) in sizes


def test_printables_1503481_exhaust_manager():
    """K2 Plus Exhaust Manager (CC BY-NC-SA, never committed): a 51.0 span."""
    m = measure.load(_source("exhaust-manager.3mf"))
    assert any(abs(v - 51.0) < 0.05 for v in m.extents)


def test_printables_1193116_recirc_mod():
    """Chamber heater recirc mod (CC BY-NC-SA STEP, never committed): a 40 x 40 section."""
    m = measure.load(_source("heat-duct.stp"))
    sizes = [tuple(round(v, 1) for v in r["size"]) for ax in "xyz"
             for h in np.linspace(*m.bounds[:, "xyz".index(ax)], 12)[1:-1] for r in measure.cut(m, ax, float(h))]
    assert any(abs(a - 40) < 0.1 and abs(b - 40) < 0.1 for a, b in sizes)
