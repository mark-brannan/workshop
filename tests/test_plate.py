import itertools
import zipfile

import numpy as np
import pytest
import trimesh

from shop.plate import BED, MARGIN, pack, write_3mf


def boxes(*dims):
    return [(f"b{i}", trimesh.creation.box(extents=d)) for i, d in enumerate(dims)]


def test_parts_land_on_the_bed_inside_the_margin_without_overlap():
    placed = pack(boxes((231, 89, 20), (92, 86, 11), (69, 113, 48), (106, 67, 96), (40, 85, 30), (46, 28, 6)))
    for p in placed:
        lo, hi = p.mesh.bounds
        assert lo[2] == pytest.approx(0)
        assert lo[0] >= MARGIN - 1e-6 and lo[1] >= MARGIN - 1e-6
        assert hi[0] <= BED[0] - MARGIN + 1e-6 and hi[1] <= BED[1] - MARGIN + 1e-6
    for a, b in itertools.combinations(placed, 2):
        (al, ah), (bl, bh) = a.mesh.bounds, b.mesh.bounds
        apart = ah[0] <= bl[0] or bh[0] <= al[0] or ah[1] <= bl[1] or bh[1] <= al[1]
        assert apart, f"{a.name} overlaps {b.name}"


def test_overfull_plate_refuses():
    with pytest.raises(ValueError, match="split the plate"):
        pack(boxes(*[(300, 150, 5)] * 3))


def test_3mf_holds_one_named_object_per_part(tmp_path):
    placed = pack(boxes((20, 20, 5), (30, 10, 5)))
    out = tmp_path / "p.3mf"
    write_3mf(placed, out)
    model = zipfile.ZipFile(out).read("3D/3dmodel.model").decode()
    assert model.count("<object ") == 2 and 'name="b0"' in model and 'name="b1"' in model


def test_placed_parts_keep_their_pose_and_sit_where_asked():
    from shop.plate import place

    a, b = boxes((20, 10, 5), (20, 10, 5))
    placed = place([("a", a[1], (-80, 26)), ("b", b[1], (80, -26))])
    for p, (x, y) in zip(placed, [(-80, 26), (80, -26)]):
        c = p.mesh.bounds.mean(axis=0)
        assert (c[0] - BED[0] / 2, c[1] - BED[1] / 2) == pytest.approx((x, y))
        assert p.mesh.bounds[0][2] == pytest.approx(0)
        assert p.mesh.extents == pytest.approx([20, 10, 5])  # not turned


def test_placing_off_the_bed_refuses():
    from shop.plate import place

    with pytest.raises(ValueError, match="off the bed"):
        place([("a", boxes((20, 10, 5))[0][1], (170, 0))])


def model(root, slug, names, *offsets):
    """A built project: ``// parts:`` line in model.scad, its bodies (5 mm cubes at ``offsets``) in out/."""
    proj = root / "projects" / slug
    (proj / "out").mkdir(parents=True)
    (proj / "model.scad").write_text(f"// parts: {', '.join(names)}\n")
    cubes = [trimesh.creation.box(extents=(5, 5, 5)).apply_translation((x, y, 2.5)) for x, y in offsets]
    stl = proj / "out" / f"{slug}_scad.stl"
    trimesh.util.concatenate(cubes).export(stl)
    return stl


@pytest.mark.parametrize("at", [None, ((-60, 0), (60, 0))], ids=["packed", "at"])
def test_every_body_of_every_model_is_its_own_named_object(tmp_path, at):
    """Two models of two bodies each make four objects named from their `// parts:` lines, not two merged ones,
    so the printer's EXCLUDE_OBJECT can drop one body; each model's bodies keep their spacing."""
    from shop.plate import lay_out

    y = model(tmp_path, "y", ["y-front", "y-back"], (0, 0), (0, 20))
    w = model(tmp_path, "wiper", ["gauge", "wiper"], (0, 0), (30, 0))
    placed = lay_out([(y, at and at[0]), (w, at and at[1])])
    out = tmp_path / "p.3mf"
    write_3mf(placed, out)
    model_xml = zipfile.ZipFile(out).read("3D/3dmodel.model").decode()
    assert model_xml.count("<object ") == 4
    assert sorted(p.name for p in placed) == ["gauge", "wiper", "y-back", "y-front"]
    c = {p.name: p.mesh.bounds.mean(axis=0) for p in placed}
    assert np.linalg.norm(c["y-back"] - c["y-front"]) == pytest.approx(20)
    assert np.linalg.norm(c["wiper"] - c["gauge"]) == pytest.approx(30)
    assert all(p.mesh.volume == pytest.approx(125) for p in placed)


def test_a_model_listed_twice_numbers_its_bodies(tmp_path):
    from shop.plate import lay_out

    y = model(tmp_path, "y", ["a", "b"], (0, 0), (10, 0))
    names = sorted(p.name for p in lay_out([(y, (-60, 0)), (y, (60, 0))]))
    assert names == ["a", "a-2", "b", "b-2"]


def tilted(root):
    """A built model of a part held off the bed on a breakaway fin: a 20 x 6 x 4 bar tilted 45° about X,
    and under it a separate fin whose top touches the bar's lowest edge. Longer in Y than X, so pack turns it."""
    proj = root / "projects" / "tilt"
    (proj / "out").mkdir(parents=True)
    (proj / "model.scad").write_text('// parts: bar-fin, bar\nbreakaway_fins = "on";\n')
    bar = trimesh.creation.box(extents=(6, 20, 4))
    bar.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 4, (1, 0, 0)))
    bar.apply_translation((0, 0, 10 - bar.bounds[0][2]))  # its lowest edge 10 up
    fin = trimesh.creation.box(extents=(1, 12, 10)).apply_translation((0, bar.vertices[bar.vertices[:, 2].argmin()][1], 5))
    stl = proj / "out" / "tilt_scad.stl"
    trimesh.util.concatenate([fin, bar]).export(stl)
    return stl


@pytest.mark.parametrize("at", [None, (40, -30)], ids=["packed", "at"])
def test_a_part_and_its_fins_go_to_the_bed_as_one(tmp_path, at):
    """Separate fin bodies travel with their part: the part keeps its tilt and its height off the bed, the fin
    stays under it, and both stay their own named objects. Packed, the pair turns together."""
    from shop.plate import lay_out
    from shop.scad import split_bodies

    stl = tilted(tmp_path)
    before = dict(zip(["bar-fin", "bar"], split_bodies(stl)))
    placed = {p.name: p.mesh for p in lay_out([(stl, at), (model(tmp_path, "y", ["y"], (0, 0)), at and (-40, 30))])}
    assert set(placed) == {"bar-fin", "bar", "y"}
    fin, bar = placed["bar-fin"], placed["bar"]
    assert fin.bounds[0][2] == pytest.approx(0) and bar.bounds[0][2] == pytest.approx(10)  # not dropped flat
    assert bar.extents[2] == pytest.approx(before["bar"].extents[2])                        # still tilted
    turned = at is None
    assert bar.extents[:2] == pytest.approx(before["bar"].extents[:2][::-1] if turned else before["bar"].extents[:2])
    gap = lambda a, b: np.linalg.norm(a.centroid - b.centroid)  # noqa: E731
    assert gap(fin, bar) == pytest.approx(gap(before["bar-fin"], before["bar"]))
    assert fin.bounds[1][2] == pytest.approx(bar.bounds[0][2])  # the fin's top still meets the bar's lowest edge
    edge = bar.vertices[bar.vertices[:, 2].argmin()][:2]
    assert (fin.bounds[0][:2] - 3 <= edge).all() and (edge <= fin.bounds[1][:2] + 3).all()  # and stands under it


def test_a_body_standing_on_another_rides_in_its_object(tmp_path):
    # Orca refuses an object with an empty first layer: a fin standing on the part goes into the part's object as a
    # second mesh, still a body of its own; a fin on the bed stays an object
    import zipfile

    import trimesh
    from shop.plate import Placed, write_3mf
    part = trimesh.creation.box((20, 20, 10)); part.apply_translation((0, 0, 5))
    rider = trimesh.creation.box((2, 2, 5)); rider.apply_translation((0, 0, 12.6))
    fin = trimesh.creation.box((2, 20, 4)); fin.apply_translation((15, 0, 2))
    write_3mf([Placed("part", part), Placed("rider", rider), Placed("fin", fin)], tmp_path / "p.3mf")
    model = zipfile.ZipFile(tmp_path / "p.3mf").read("3D/3dmodel.model").decode()
    assert model.count("<item ") == 2 and model.count("<component ") == 2
    assert '<object id="4" name="part" type="model"><components><component objectid="1"/><component objectid="2"/>' in model
