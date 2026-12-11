"""Tests for the clip-in filament buffer side mount: the owner's clips and holes kept, a 2.5 plate, root fillets,
and a 45° print pose that stands on its bed strip and one breakaway fin."""

import re
from pathlib import Path

import numpy as np
import pytest
import trimesh
from shapely.geometry import Point, Polygon
from shop.scad import build_scad, find_openscad

HERE = Path(__file__).parent
pytestmark = pytest.mark.skipif(find_openscad() is None, reason="openscad not found")
PLATE_T = 2.5


def _build(tmp_path_factory, name, part):
    d = tmp_path_factory.mktemp(name)
    src = (HERE / "model.scad").read_text()
    (d / "model.scad").write_text(re.sub(r'^part = "\w+";', f'part = "{part}";', src, flags=re.M))
    return trimesh.load(build_scad(d / "model.scad", d, name, render=False)["stl"])


@pytest.fixture(scope="module")
def use(tmp_path_factory):
    return _build(tmp_path_factory, "use", "use")


@pytest.fixture(scope="module")
def ref():
    return trimesh.util.concatenate([trimesh.load(HERE / "ref_mount_body.stl"), trimesh.load(HERE / "ref_mount_tab.stl")])


@pytest.fixture(scope="module")
def printed(tmp_path_factory):
    return _build(tmp_path_factory, "printed", "print")


def section(m, z):
    s = m.section([0, 0, 1], [0, 0, z])
    out = Polygon()
    for d in s.discrete:  # loops XORed, so a hole stays a hole
        out = out.symmetric_difference(Polygon(d[:, :2]).buffer(0))
    return out


def test_use_pose_size(use):
    # closedness is checked on the printed pose, the mesh that is sliced
    assert use.bounds[0][2] == pytest.approx(0, abs=1e-6)
    assert use.extents[2] == pytest.approx(PLATE_T + 28.33, abs=0.05)


def test_plate_is_2_5_and_solid_through(use):
    # open plate: material just under the plate top, none just over it
    assert section(use, PLATE_T - 0.1).contains(Point(40, 60))
    assert not section(use, PLATE_T + 0.1).contains(Point(40, 60))


def test_clips_and_holes_match_the_owners_mesh(use, ref):
    # every clip's inner face, hook catch and reach, measured from the plate top, as in the owner's mesh (plate top 5)
    for dz in (10, 24.5, 25.5, 26.5):
        a, b = section(use, PLATE_T + dz), section(ref, 5 + dz)
        assert a.symmetric_difference(b).area < 0.04 * b.area, dz  # the owner's corner roundings, ~0.3, aren't redrawn
    plate = section(use, 1.0)
    for y in (45, 75):  # the screw holes: open through, at x 10, 4.3 across
        assert not plate.contains(Point(10, y)) and plate.contains(Point(10 + 2.4, y))


def test_clip_roots_are_filleted(use):
    # 0.5 above the plate, each clip's root is wider than the clip: by the end fillets in Y, the inner one in X
    root = section(use, PLATE_T + 0.5)
    for x0, y0 in ((19.93, 23), (19.93, 87), (57.93, 23), (57.93, 87)):
        g = [p for p in getattr(root, "geoms", [root]) if p.intersects(Polygon([(x0, y0), (x0 + 3, y0), (x0 + 3, y0 + 10), (x0, y0 + 10)]))]
        y_span = g[0].bounds[3] - g[0].bounds[1]
        assert y_span > 12.5, (x0, y0, y_span)  # a radius-3 fillet is 1.34 wide at 0.5 up


def _bodies(printed):
    """The part, the two fins on the bed, and the two hook fins standing on the plate top."""
    part, *rest = sorted(printed.split(), key=lambda b: -b.volume)
    on_bed = [b for b in rest if b.bounds[0][2] < 0.05]
    return part, on_bed, [b for b in rest if b.bounds[0][2] >= 0.05]


def test_print_pose_is_part_and_four_fins(printed):
    bodies = printed.split()
    assert len(bodies) == 5 and all(b.is_watertight for b in bodies)
    assert printed.bounds[0][2] == pytest.approx(0, abs=1e-6)
    part, fins, hook_fins = _bodies(printed)
    assert len(fins) == 2 and len(hook_fins) == 2
    for b, least in [(part, 240)] + [(f, 300) for f in fins]:  # mm² flat on the bed: the 2.1 chamfer strip; fin feet
        on_bed = (b.face_normals[:, 2] < -0.99) & (b.triangles_center[:, 2] < 0.05)
        assert b.area_faces[on_bed].sum() > least
    assert 20000 < part.volume < 26000  # mm3: the owner's 38,476 less half its plate
    assert sum(f.volume for f in fins) < 0.15 * part.volume
    assert all(f.volume < 650 for f in hook_fins)  # mm3: 36 tall, 1.0 thick, 10 long, on a 6 foot


@pytest.mark.parametrize("which", ["printed", "under_printed"])
def test_nothing_starts_in_mid_air(which, request):
    # the upper hooks' tips hang lowest in the 45° pose; with the hook fins under them, every layer of the part and
    # every fin grows from the one below (shop.hanging: what the build warns on)
    from shop.hanging import hanging
    assert hanging(request.getfixturevalue(which)) == []


@pytest.mark.parametrize("which", ["printed", "under_printed"])
def test_hook_fins_reach_the_tips_and_touch_only_at_ribs(which, request):
    m = request.getfixturevalue(which)
    part, _, hook_fins = _bodies(m)
    for f in hook_fins:  # five bodies (above): each hook fin stands clear of the part, or the union would join them
        near = part.vertices[(part.vertices[:, 1] >= f.bounds[0][1]) & (part.vertices[:, 1] <= f.bounds[1][1])
                             & (part.vertices[:, 0] >= f.bounds[0][0]) & (part.vertices[:, 0] <= f.bounds[1][0] + 0.1)
                             & (part.vertices[:, 2] > f.bounds[0][2] + 5)]
        tip_z = near[:, 2].min()  # the hook's tip: the lowest of the part over the fin
        assert tip_z < f.bounds[1][2] < tip_z + 2  # the ribs run up the catch face, 1.7 back from the tip


def test_every_layer_so_far_stands_over_its_supports(printed):
    # mid-print, the centre of mass of what is printed up to z must sit over the bed strip or a fin it has reached
    part, fins, _ = _bodies(printed)  # the hook fins stand on the part; they hold nothing up
    strip = part.vertices[part.vertices[:, 2] < 0.05][:, 0]
    reach = [(f.bounds[1][2], f.centroid[0]) for f in fins]  # a fin's top is its ribs, where they meet the plate
    area = moment = 0.0
    margins = []
    for z in np.arange(0.1, part.bounds[1][2], 0.2):
        s = section(part, z)
        area, moment = area + s.area, moment + s.area * s.centroid.x
        left = min([strip.min()] + [x for h, x in reach if h <= z])
        margins.append((min(moment / area - left, strip.max() - moment / area), round(z, 1)))
    assert min(margins)[0] > 0.2, min(margins)  # mm inside the support's edge; the brim holds the rest


def test_nothing_overhangs_past_45_in_print_pose(printed):
    part = max(printed.split(), key=lambda b: b.volume)
    down = (part.face_normals[:, 2] < -np.cos(np.radians(45)) - 0.02) & (part.triangles_center[:, 2] > 0.05)
    assert part.area_faces[down].sum() < 12  # mm²: below the overhang check's floor


@pytest.fixture(scope="module")
def under(tmp_path_factory):
    d = tmp_path_factory.mktemp("under")
    src = (HERE / "model.scad").read_text()
    src = re.sub(r'^part = "\w+";', 'part = "use";', src, flags=re.M)
    src = re.sub(r'^mount_holes = "\w+";', 'mount_holes = "under";', src, flags=re.M)
    (d / "model.scad").write_text(src)
    return trimesh.load(build_scad(d / "model.scad", d, "under", render=False)["stl"])


def test_holes_behind_the_buffer_have_no_tab_and_three_countersunk_holes(under):
    assert under.bounds[0][0] == pytest.approx(19.93, abs=0.1)        # no side tab
    assert under.extents[2] == pytest.approx(4.0 + 28.33, abs=0.05)   # plate 4: the clips keep their reach off its top
    low, high = section(under, 0.5), section(under, 3.9)
    for x, y in [(x, y) for x in (25.43, 55.43) for y in (17.5, 47.5, 77.5, 107.5)]:
        assert not low.contains(Point(x, y))                    # the 4.3 bore
        assert low.contains(Point(x + 3.0, y))               # land round the bore at the panel side
        assert not high.contains(Point(x + 3.0, y))          # opened to the countersink near the top


# Fit on the printed meshes: the mount, broken off its fins and turned from the 45° print pose back onto the panel,
# seated over the printer's two bracket screws, 30 apart (README). The stand-in screws are M4 (pencil): shanks 4
# across in the 4.3 holes, and in the holes behind the buffer a 90° flat head 8.4 across, flush with the plate top.
# Both hole layouts read the same mirrored, so the test checks what engages: a nudge of 0.5 meets a screw.
HOLES = {"tab": [(10, 45), (10, 75)], "under": [(x, y) for x in (25.43, 55.43) for y in (17.5, 47.5, 77.5, 107.5)]}
LIFT = (19.93 + 41 + 0.02 - 2.0) / np.sqrt(2)  # model.scad's print_pose() lift, undone below by a turn


@pytest.fixture(scope="module")
def under_printed(tmp_path_factory):
    d = tmp_path_factory.mktemp("under_printed")
    src = re.sub(r'^mount_holes = "\w+";', 'mount_holes = "under";', (HERE / "model.scad").read_text(), flags=re.M)
    (d / "model.scad").write_text(src)
    return trimesh.load(build_scad(d / "model.scad", d, "under_printed", render=False)["stl"])


@pytest.fixture(scope="module")
def screws(tmp_path_factory):
    out = {}
    for layout, top, head in (("tab", PLATE_T, ""), ("under", 4.0, "translate([0, 0, 4.0 - 2.2]) cylinder(h = 2.2, d1 = 4, d2 = 8.4);")):
        d = tmp_path_factory.mktemp(f"screws_{layout}")
        each = "".join(f"translate([{x}, {y}, 0]) {{ translate([0, 0, -6]) cylinder(h = {top} + 12, d = 4); {head} }}\n"
                       for x, y in HOLES[layout])
        (d / "screws.scad").write_text(f"$fn = 64;\nunion() {{\n{each}}}\n")
        out[layout] = trimesh.load(build_scad(d / "screws.scad", d, "screws", render=False)["stl"])
    return out


@pytest.mark.parametrize("move, engaged", [
    ("", False),                          # seated: every screw clear in its hole
    ("translate([0.5, 0, 0])", True),     # half a millimetre across: a bore wall meets a shank
    ("translate([0, 0.5, 0])", True),     # half a millimetre along: the same
    ("translate([0, 0, 40])", False),     # lifted clear off the screws (control)
])
@pytest.mark.parametrize("layout", ["tab", "under"])
def test_the_printed_mount_seats_over_the_bracket_screws(tmp_path, printed, under_printed, screws, layout, move, engaged):
    from shop.testing import seated_overlap
    mesh = printed if layout == "tab" else under_printed
    part = max(mesh.split(), key=lambda b: b.volume)                   # the fins break off before it goes on
    place = f"{move} rotate([0, -45, 0]) translate([0, 0, {-LIFT}])"
    # 0.05 mm³, not 0: seated, the flush heads in y 17.5 share 0.004 mm³ each with the foot of the next clip's end
    # root fillet, which starts 0.05 inside the plate and so hangs 0.01 into the countersink's rim
    assert (seated_overlap(tmp_path, screws[layout], part, place) > 0.05) == engaged
