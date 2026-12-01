"""Rear exhaust shell B1 and its slide door: sizes, closed solids, nothing flat overhead on the bed,
the door seated in its slot with clearance, shut when in and clear when pulled, and the chute on the
side the screw ears say."""

import shutil
from pathlib import Path

import numpy as np
import pytest
import trimesh
from shop.scad import build_scad, find_openscad
from shop.testing import ray_hits, seated_overlap

HERE = Path(__file__).parent
pytestmark = pytest.mark.skipif(find_openscad() is None, reason="openscad not found")
D, CX, Y_B, Y_DOOR, Y_END = 56.0, 40.5, -50.6, -60.6, -75.2
EARS = [(15.0, 67.1), (66.0, 67.1)]


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    d = tmp_path_factory.mktemp("exhaust")
    for f in ("model.scad", "part-shell.scad", "part-door.scad"):
        shutil.copy(HERE / f, d / f)
    (d / "part-fit.scad").write_text('include <model.scad>\npart = "fit";\n')
    (d / "part-pulled.scad").write_text('include <model.scad>\npart = "fit";\ndoor_pull = 60;\n')
    return {n: trimesh.load(build_scad(d / f"part-{n}.scad", d, n, render=False)["stl"]) for n in ("shell", "door", "fit", "pulled")}


def test_shell_bounds_volume_closed(built):
    s = built["shell"]
    assert s.is_watertight
    assert np.allclose(s.bounds, [[-155.6, -72, 0], [155.6, -Y_END, D]], atol=0.05)   # on the bed: y is turned over
    assert 190_000 < s.volume < 250_000
    assert len(s.split()) == 1


def test_door_bounds_volume_closed(built):
    d = built["door"]
    assert d.is_watertight
    assert np.allclose(d.bounds, [[-22.7, D / 2 + 0.5, 0], [22.7, D / 2 + D + 3.3, 8]], atol=0.05)
    assert 5000 < d.volume < 6500


@pytest.mark.parametrize("part", ["shell", "door"])
def test_nothing_flat_overhead_on_the_bed(built, part):
    m = built[part]
    n, c, a = m.face_normals, m.triangles_center, m.area_faces
    flat = (n[:, 2] < -np.cos(np.radians(45)) - 1e-3) & (c[:, 2] > 0.01)
    assert a[flat].sum() < 1.0, c[flat][:5]


def test_door_seats_clear_of_the_shell(built, tmp_path):
    # both in their print poses; the move is the hand's: door stood up and slid in, shell left face down
    place = f"translate([0, 0, {D}]) rotate([180, 0, 0]) rotate([90, 0, 0]) translate([{CX}, {-D / 2}, {-(Y_DOOR - 0.3)}])"
    assert seated_overlap(tmp_path, built["shell"], built["door"], place) == 0
    nudged = place.replace("rotate([90, 0, 0])", "translate([0, 0.5, 0]) rotate([90, 0, 0])")
    assert seated_overlap(tmp_path, built["shell"], built["door"], nudged) > 10      # 0.3 a side: half a millimetre off rubs


def test_door_shuts_the_throat_and_clears_it(built):
    for x in (CX - 19, CX, CX + 19):
        for z in (3, 28, 50):
            shut = [h[1] for h in ray_hits(built["fit"], (x, 0, z), (0, -1, 0))]
            assert shut and shut[0] == pytest.approx(Y_DOOR - 0.3, abs=0.01), (x, z)   # the door, 10 below the pill's line
            assert ray_hits(built["pulled"], (x, 0, z), (0, -1, 0)) == [], (x, z)


def test_chute_is_on_the_ears_side_not_its_mirror(built):
    s = built["fit"]
    for x, y in EARS:
        assert ray_hits(s, (x, y, 100), (0, 0, -1)) == []                 # screw holes run clean through
        assert len(ray_hits(s, (-x, y, 100), (0, 0, -1))) == 0 and s.bounds[1][1] > y   # mirrored: no shell there at all
    assert ray_hits(s, (CX, 40, 100), (0, 0, -1))[0][2] == pytest.approx(D, abs=0.01)  # the flat face covers the chute
    assert len(ray_hits(s, (CX, 40, 100), (0, 0, -1))) == 2               # and nothing but the face: open to the panel


def test_ribs_are_open_but_for_three_thin_slats(built):
    s, xi, rib_y, pitch, tv, run = built["fit"], CX - 22.38, Y_B + 2.4 + 61.7, 22.0, 1.3, 8.0
    for i in range(3):                                                # each slat: two lines thick, leaning down into the chute
        y = rib_y - i * pitch
        for dx, dy in ((4, 4), (7, 7)):                               # clear of the rib the top slat stands on
            ys = [h[1] for h in ray_hits(s, (xi - dx, y + dy + 5, 28), (0, -1, 0)) if h[1] > y + dy - 1]
            assert ys[0] - ys[1] == pytest.approx(tv, abs=0.01), (i, dx)
    for i in range(2):                                                # between slats, straight across: open to the plenum
        hit = ray_hits(s, (CX, rib_y - i * pitch - 6, 28), (-1, 0, 0))
        assert all(h[0] < xi - 40 for h in hit), (i, hit[:1])
