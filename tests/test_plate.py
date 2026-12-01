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
