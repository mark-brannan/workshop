"""`shop build` finds a project by path or bare slug, and refuses a name that holds no model rather than build nothing."""

from shop import build


def test_a_bare_slug_builds_the_project_under_projects(tmp_path, monkeypatch):
    proj = tmp_path / "projects" / "widget"
    proj.mkdir(parents=True)
    (proj / "model.scad").write_text("cube(1);")
    monkeypatch.setattr(build, "ROOT", tmp_path)
    monkeypatch.chdir(tmp_path / "projects")   # from here "widget" is also a path; from elsewhere only the slug works
    built = []
    monkeypatch.setattr(build, "build_project", lambda p: built.append(p) or 0)
    monkeypatch.chdir(tmp_path.parent)
    assert build.main(["shop build", "widget"]) == 0
    assert built == [proj]


def test_a_name_with_no_model_fails_loudly(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(build, "ROOT", tmp_path)
    (tmp_path / "projects").mkdir()
    monkeypatch.setattr(build, "build_project", lambda p: 0)
    assert build.main(["shop build", "nope"]) == 2
    assert "nope" in capsys.readouterr().err
