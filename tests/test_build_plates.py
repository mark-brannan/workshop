"""`shop build` of a project rebuilds each plate that lists one of its parts, and no other."""

import zipfile

import numpy as np
import pytest
import trimesh

from shop import build, plate, slicer3mf


def test_build_rebuilds_the_plates_that_list_the_project(tmp_path, monkeypatch):
    proj = tmp_path / "projects" / "vent"
    (tmp_path / "plates").mkdir()
    (tmp_path / "plates" / "uses.plate").write_text("# a plate\nprojects/vent/out/vent_test.stl\nprojects/other/out/other_scad.stl\n")
    (tmp_path / "plates" / "other.plate").write_text("projects/other/out/other_scad.stl\n")
    monkeypatch.setattr(build, "ROOT", tmp_path)
    monkeypatch.setattr(plate, "ROOT", tmp_path)
    built = []
    monkeypatch.setattr(plate, "build", lambda f: built.append(f.name))
    assert build.rebuild_plates([proj]) == 0
    assert built == ["uses.plate"]


def test_a_plate_that_cannot_be_rebuilt_fails_the_build(tmp_path, monkeypatch, capsys):
    (tmp_path / "plates").mkdir()
    (tmp_path / "plates" / "uses.plate").write_text("projects/vent/out/vent_test.stl\n")
    monkeypatch.setattr(build, "ROOT", tmp_path)
    monkeypatch.setattr(plate, "ROOT", tmp_path)

    def refuse(f):
        raise SystemExit("does not fit the bed")

    monkeypatch.setattr(plate, "build", refuse)
    assert build.rebuild_plates([tmp_path / "projects" / "vent"]) == 1
    assert "not rebuilt" in capsys.readouterr().out


def test_a_plate_of_two_built_projects_is_built_once_and_a_named_plate_with_it(tmp_path, monkeypatch):
    (tmp_path / "plates").mkdir()
    (tmp_path / "plates" / "both.plate").write_text("projects/a/out/a_scad.stl\nprojects/b/out/b_scad.stl\n")
    (tmp_path / "plates" / "changed.plate").write_text("projects/c/out/c_scad.stl\n")
    for name in "ab":
        (tmp_path / "projects" / name).mkdir(parents=True)
        (tmp_path / "projects" / name / "model.scad").write_text("cube(1);")
    monkeypatch.setattr(build, "ROOT", tmp_path)
    monkeypatch.setattr(plate, "ROOT", tmp_path)
    monkeypatch.chdir(tmp_path)
    done = []
    monkeypatch.setattr(build, "build_project", lambda p: done.append(p.name) or 0)
    monkeypatch.setattr(plate, "build", lambda f: done.append(f.name))
    assert build.main(["shop build", "a", "b", "plates/changed.plate", "plates/both.plate"]) == 0
    assert done == ["a", "b", "both.plate", "changed.plate"]


def test_parallel_builds_print_in_the_order_named_and_one_failure_fails_the_run(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(build, "_build_apart", {tmp_path / "a": (0, "x\n"), tmp_path / "b": (1, "y\n")}.__getitem__)
    assert build.build_projects([tmp_path / "a", tmp_path / "b"], jobs=2) == (1, [tmp_path / "a"])
    assert capsys.readouterr().out.startswith("x\ny\n")


def test_a_parallel_build_runs_each_project_apart_and_leaves_the_plates(tmp_path, monkeypatch):
    ran = []
    monkeypatch.setattr(build.subprocess, "run", lambda cmd, **kw: ran.append(cmd) or build.subprocess.CompletedProcess(cmd, 3))
    assert build._build_apart(tmp_path) == (3, "")
    assert ran[0][1:] == ["-u", "-m", "shop.build", "--no-plates", str(tmp_path)]
    (tmp_path / "model.scad").write_text("cube(1);")
    monkeypatch.setattr(build, "build_project", lambda p: 0)
    monkeypatch.setattr(build, "rebuild_plates", lambda *a: pytest.fail("--no-plates rebuilt the plates"))
    assert build.main(["shop build", "--no-plates", str(tmp_path)]) == 0


def test_a_project_that_raises_leaves_its_own_plate_and_not_the_others(tmp_path, monkeypatch):
    (tmp_path / "plates").mkdir()
    for name in ("bad", "good"):
        (tmp_path / "plates" / f"{name}.plate").write_text(f"projects/{name}/out/{name}_scad.stl\n")
        (tmp_path / "projects" / name).mkdir(parents=True)
        (tmp_path / "projects" / name / "model.scad").write_text("cube(1);")
    monkeypatch.setattr(build, "ROOT", tmp_path)
    monkeypatch.setattr(plate, "ROOT", tmp_path)
    monkeypatch.chdir(tmp_path)
    done = []

    def one(p):
        if p.name == "bad":
            raise RuntimeError("export failed")
        done.append(p.name)
        return 0

    monkeypatch.setattr(build, "build_project", one)
    monkeypatch.setattr(plate, "build", lambda f: done.append(f.name))
    assert build.main(["shop build", "bad", "good", "projects/good"]) == 1
    assert done == ["good", "good.plate"]


def slab(hole_x=0.0, fan=False):
    """A 40 x 20 x 4 mm slab with a 6 mm square through hole; ``fan`` cuts each face into four triangles, not two.

    Every corner lies on the top or the bottom face, so a moved hole shows only between its corners.
    """
    ring = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    v = [(20 * x, 10 * y, z) for z in (0, 4) for x, y in ring] + [(hole_x + 3 * x, 3 * y, z) for z in (0, 4) for x, y in ring]
    f = []
    for i in range(4):
        j = (i + 1) % 4
        for a, b, c, d in ((j, i, 8 + i, 8 + j), (4 + i, 4 + j, 12 + j, 12 + i), (i, j, 4 + j, 4 + i), (8 + j, 8 + i, 12 + i, 12 + j)):
            if fan:
                v.append(tuple(np.mean([v[a], v[b], v[c], v[d]], axis=0)))
                m = len(v) - 1
                f += [(a, b, m), (b, c, m), (c, d, m), (d, a, m)]
            else:
                f += [(a, b, c), (a, c, d)]
    return trimesh.Trimesh(v, f)


@pytest.fixture
def sliced_plate(tmp_path, monkeypatch):
    """A built plate of one slab whose 3MF was then saved from the slicer; returns the part, the plate and the 3MF."""
    monkeypatch.setattr(plate, "ROOT", tmp_path)
    monkeypatch.setattr("shop.render.render_png", lambda *a, **k: None)
    part = tmp_path / "projects" / "vent" / "out" / "vent_slab.stl"
    part.parent.mkdir(parents=True)
    slab().export(part)
    f = tmp_path / "plates" / "p.plate"
    f.parent.mkdir()
    f.write_text("projects/vent/out/vent_slab.stl\n")
    tmf = plate.build(f)
    with zipfile.ZipFile(tmf, "a") as z:
        z.writestr(slicer3mf.SETTINGS, "{}")
    return part, f, tmf


def test_the_same_solid_in_other_triangles_keeps_the_slicer_settings(sliced_plate):
    part, f, tmf = sliced_plate
    saved = tmf.read_bytes()
    again = slab(fan=True)
    assert len(again.faces) != len(slab().faces) and again.is_watertight
    again.export(part)
    plate.build(f)
    assert tmf.read_bytes() == saved
    assert not (tmf.parent / "printed").exists()


def test_the_same_triangles_in_another_order_keep_the_slicer_settings(sliced_plate):
    part, f, tmf = sliced_plate
    saved = tmf.read_bytes()
    m = slab()
    trimesh.Trimesh(m.vertices, m.faces[::-1]).export(part)
    plate.build(f)
    assert tmf.read_bytes() == saved


@pytest.mark.parametrize("shift", [0.05, 5.0])
def test_a_moved_hole_rebuilds_the_plate_without_its_settings(sliced_plate, shift):
    part, f, tmf = sliced_plate
    saved, was, now = tmf.read_bytes(), slab(), slab(hole_x=shift)
    assert now.is_watertight and now.volume == pytest.approx(was.volume) and now.bounds == pytest.approx(was.bounds)
    now.export(part)
    plate.build(f)
    assert slicer3mf.read_prior(tmf) is None
    assert [p.read_bytes() for p in (tmf.parent / "printed").iterdir()] == [saved]


@pytest.mark.parametrize("damage", [lambda b: b[:200], lambda b: b"", lambda b: b"version https://git-lfs.github.com/spec/v1\noid sha256:0\nsize 1\n"],
                         ids=["truncated", "empty", "lfs-pointer"])
def test_an_unreadable_plate_stl_rebuilds_the_plate(sliced_plate, damage):
    _, f, tmf = sliced_plate
    stl = tmf.with_suffix(".stl")
    whole = stl.read_bytes()
    stl.write_bytes(damage(whole))
    plate.build(f)
    assert stl.read_bytes() == whole
    assert slicer3mf.read_prior(tmf) is None


def test_small_changes_do_not_add_up_unseen(sliced_plate):
    part, f, tmf = sliced_plate
    for shift in (0.004, 0.008):
        slab(hole_x=shift).export(part)
        plate.build(f)
    assert slicer3mf.read_prior(tmf) is None
