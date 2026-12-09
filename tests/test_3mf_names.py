import zipfile

import pytest

from shop.scad import build_scad, find_openscad

pytestmark = pytest.mark.skipif(find_openscad() is None, reason="openscad not installed")


def objects(tmf):
    return zipfile.ZipFile(tmf).read("3D/3dmodel.model").decode()


def test_one_body_is_named_for_the_part_not_the_tool(tmp_path):
    (tmp_path / "m.scad").write_text("// parts: lid\ncube(10);")
    out = build_scad(tmp_path / "m.scad", tmp_path, "box_scad", render=False, threemf=True)
    assert 'name="lid"' in objects(out["3mf"]) and "OpenSCAD Model" not in objects(out["3mf"])


def test_undeclared_one_body_takes_the_project_name(tmp_path):
    (tmp_path / "m.scad").write_text("cube(10);")
    out = build_scad(tmp_path / "m.scad", tmp_path, "box_scad", render=False, threemf=True)
    assert 'name="box"' in objects(out["3mf"])


def test_bodies_take_declared_names_front_to_back_then_left_to_right(tmp_path):
    (tmp_path / "m.scad").write_text("// parts: front-left, front-right, back\ncube(5);translate([10,0,0])cube(5);translate([0,10,0])cube(5);")
    out = build_scad(tmp_path / "m.scad", tmp_path, "p_scad", render=False, threemf=True)
    m = objects(out["3mf"])
    assert [n in m for n in ("front-left", "front-right", "back")] == [True] * 3 and "3mf_warning" not in out


def test_a_sealed_cavity_stays_in_its_body_not_an_object_of_its_own(tmp_path):
    from shop.scad import split_bodies

    (tmp_path / "m.scad").write_text("// parts: box, block\ndifference() { cube(10); translate([2,2,2]) cube(6); }\ntranslate([20,0,0]) cube(5);")
    out = build_scad(tmp_path / "m.scad", tmp_path, "p_scad", render=False, threemf=True)
    assert objects(out["3mf"]).count("<object ") == 2 and "3mf_warning" not in out
    box, block = split_bodies(out["stl"])
    assert box.volume == pytest.approx(1000 - 216) and block.volume == pytest.approx(125)


def test_missing_names_warn_and_fall_back_to_a_numbered_name(tmp_path):
    (tmp_path / "m.scad").write_text("cube(5);translate([10,0,0])cube(5);")
    out = build_scad(tmp_path / "m.scad", tmp_path, "p_scad", render=False, threemf=True)
    assert "declare a name per part" in out["3mf_warning"] and 'name="p-1"' in objects(out["3mf"])



FINNED = """// parts: bar, bar-fin
breakaway_fins = "on"; // [on, off, only]
if (breakaway_fins != "only") translate([0, 0, 10]) cube([6, 20, 4]);
if (breakaway_fins != "off") translate([2.5, 4, 0]) cube([1, 12, 10]);   // its top touches the bar's underside
"""


def test_fins_are_objects_of_their_own_where_they_touch_the_part(tmp_path):
    """A fin that touches the part is not unioned into it: two bodies in the STL, two named objects in the 3MF,
    each where the model put it."""
    from shop.scad import split_bodies

    (tmp_path / "m.scad").write_text(FINNED)
    out = build_scad(tmp_path / "m.scad", tmp_path, "tilt_scad", render=False, threemf=True)
    m = objects(out["3mf"])
    assert m.count("<object ") == 2 and 'name="bar-fin"' in m and 'name="bar"' in m and "3mf_warning" not in out
    bar, fin = split_bodies(out["stl"])   # front to back: the bar starts at y 0, the fin at y 4
    assert fin.volume == pytest.approx(120) and bar.volume == pytest.approx(480)
    assert fin.bounds[1][2] == pytest.approx(10) and bar.bounds[0][2] == pytest.approx(10)
    assert sorted(p.name for p in tmp_path.iterdir()) == ["m.scad", "tilt_scad.3mf", "tilt_scad.stl"]


def test_the_same_model_without_the_breakaway_fins_variable_is_one_welded_body(tmp_path):
    (tmp_path / "m.scad").write_text(FINNED.replace('breakaway_fins = "on";', 'breakaway_fins = true;').replace('"only"', "0").replace('"off"', "0"))
    out = build_scad(tmp_path / "m.scad", tmp_path, "tilt_scad", render=False, threemf=True)
    assert objects(out["3mf"]).count("<object ") == 1
