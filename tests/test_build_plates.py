"""`shop build` of a project rebuilds each plate that lists one of its parts, and no other."""

from shop import build, plate


def test_build_rebuilds_the_plates_that_list_the_project(tmp_path, monkeypatch):
    proj = tmp_path / "projects" / "vent"
    (tmp_path / "plates").mkdir()
    (tmp_path / "plates" / "uses.plate").write_text("# a plate\nprojects/vent/out/vent_test.stl\nprojects/other/out/other_scad.stl\n")
    (tmp_path / "plates" / "other.plate").write_text("projects/other/out/other_scad.stl\n")
    monkeypatch.setattr(build, "ROOT", tmp_path)
    monkeypatch.setattr(plate, "ROOT", tmp_path)
    built = []
    monkeypatch.setattr(plate, "build", lambda f: built.append(f.name))
    assert build.rebuild_plates(proj) == 0
    assert built == ["uses.plate"]


def test_a_plate_that_cannot_be_rebuilt_fails_the_build(tmp_path, monkeypatch, capsys):
    (tmp_path / "plates").mkdir()
    (tmp_path / "plates" / "uses.plate").write_text("projects/vent/out/vent_test.stl\n")
    monkeypatch.setattr(build, "ROOT", tmp_path)
    monkeypatch.setattr(plate, "ROOT", tmp_path)

    def refuse(f):
        raise SystemExit("does not fit the bed")

    monkeypatch.setattr(plate, "build", refuse)
    assert build.rebuild_plates(tmp_path / "projects" / "vent") == 1
    assert "not rebuilt" in capsys.readouterr().out
