"""The draft holds together at any size: panels meet, nothing touches the spool or the holder, the wall goes on one way round."""

import re
from itertools import combinations
from pathlib import Path

import ezdxf
import numpy as np
import pytest
import trimesh

from shop.held import check_held, format_held
from shop.scad import OpenSCAD, build_scad, find_openscad
from shop.testing import seated_overlap

SCAD = Path(__file__).with_name("model.scad")
PANELS = ["wall", "door", "bottom", "top", "left", "right"]
STANDINS = ["beam", "holder", "spools", "screws", "desiccant"]
SIZES = {"one": {}, "two": {"spools": 2}, "thick": {"sheet": 6}, "narrow spool": {"spool_d": 195, "spool_w": 42}}

pytestmark = pytest.mark.skipif(find_openscad() is None, reason="openscad not found on this box")


def value(name):
    return float(re.search(rf"^{name} = ([\d.]+);", SCAD.read_text(), re.M).group(1))


def export(tmp, part, **over):
    out = Path(tmp) / f"{part}.stl"
    defs = ['mode="3d"', f'part="{part}"', *(f"{k}={v}" for k, v in over.items())]
    OpenSCAD().run(SCAD, out, *[a for d in defs for a in ("-D", d)])
    return trimesh.load(out, force="mesh")


@pytest.fixture(scope="module", params=SIZES, ids=str)
def box(request, tmp_path_factory):
    over = SIZES[request.param]
    tmp = tmp_path_factory.mktemp("box")
    return over, {p: export(tmp, p, **over) for p in PANELS + STANDINS}


def shared(a, b):
    m = trimesh.boolean.intersection([a, b], engine="manifold")
    return 0.0 if m.is_empty else abs(m.volume)


def test_no_panel_cuts_into_another_or_into_what_is_there(box):
    _, m = box
    for a, b in [*combinations(PANELS, 2), *((p, s) for p in PANELS for s in STANDINS)]:
        assert shared(m[a], m[b]) < 1, (a, b)


def test_the_five_welded_panels_leave_no_gap(box):
    over, m = box
    t = over.get("sheet", value("sheet"))
    lo, hi = (np.array([m[p].bounds[i] for p in PANELS]) for i in (0, 1))
    wall, door, bottom, top, left, right = range(6)
    for p in (bottom, top, left, right):
        assert lo[p][0] == pytest.approx(hi[wall][0])
        assert hi[p][0] == pytest.approx(lo[door][0] - value("gasket"))
    assert lo[left][2] == pytest.approx(hi[bottom][2]) and hi[left][2] == pytest.approx(lo[top][2])
    assert lo[left][1] == pytest.approx(lo[wall][1]) and hi[right][1] == pytest.approx(hi[wall][1])
    assert hi[wall][0] - lo[wall][0] == pytest.approx(t)


def test_the_spool_and_the_spindle_are_inside_with_their_clearance(box):
    over, m = box
    spool, holder = m["spools"].bounds, m["holder"].bounds
    assert m["top"].bounds[0][2] - spool[1][2] == pytest.approx(value("clear_r"), abs=0.1)
    assert spool[0][2] - m["desiccant"].bounds[1][2] > value("clear_r")
    assert m["door"].bounds[0][0] - holder[1][0] >= value("tip_clear")
    assert m["door"].bounds[0][0] - spool[1][0] >= value("clear_x")


def test_only_one_spool_fits_the_spindle_there_is(box):
    over, m = box
    longer = m["holder"].bounds[1][0] - value("reach")
    assert longer == pytest.approx(52 if over.get("spools") == 2 else 0)


def test_the_wall_goes_over_the_spindle_and_screws_one_way_round(tmp_path):
    """The screw holes sit toward the beam, so the wall's mirror image must not go on."""
    stand = trimesh.util.concatenate([export(tmp_path, "holder"), export(tmp_path, "screws")])
    flat, placed = export(tmp_path, "wall_flat"), export(tmp_path, "wall")
    x, y, z = placed.bounds[0]
    turn = f"translate([{x}, {y}, {z}]) rotate([90, 0, 90])"
    assert seated_overlap(tmp_path, stand, flat, turn) < 1
    width = flat.bounds[1][0]
    assert seated_overlap(tmp_path, stand, flat, f"{turn} translate([{width}, 0, 0])", mirror="[1, 0, 0]") > 50


def test_the_screws_hold_the_wall_against_the_box_s_weight_and_a_pull_on_it(tmp_path):
    """Service loads: the box's own weight, a pull toward the door. The other panels are welded to this one."""
    held = check_held("wall", export(tmp_path, "wall"), {"screws": export(tmp_path, "screws")},
                      loads={"weight": (0, 0, -1), "pull": (1, 0, 0)})
    print(format_held(held))
    assert {load.verdict for load in held.loads} == {"blocked"}


def test_cut_sheet_is_six_panels_and_six_holes(tmp_path):
    paths = build_scad(SCAD, tmp_path, "sheet", two_d=True, render=False)
    doc = ezdxf.readfile(paths["dxf"])
    assert doc.units == ezdxf.units.MM
    assert {e.dxf.layer for e in doc.modelspace()} == {"cut"}
    mesh = trimesh.load(paths["stl"], force="mesh")
    parts = mesh.split()
    assert len(parts) == 6
    assert sum((2 - p.euler_number) // 2 for p in parts) == 6      # spindle, four screws, tube exit
    assert mesh.bounds[1] - mesh.bounds[0] == pytest.approx([458, 522, 3], abs=1)
    assert 600_000 < mesh.volume < 680_000


def test_the_two_big_panels_are_wider_than_the_listed_laser_bed(box):
    """200 x 300 is Omtech's listing for the K40+: a 200 spool's box cannot be cut whole on it."""
    _, m = box
    fits = {p: sorted(np.ptp(m[p].bounds, axis=0))[1] <= 200 for p in PANELS}
    assert not fits["wall"] and not fits["door"]
    assert all(fits[p] for p in ("bottom", "top", "left", "right"))
