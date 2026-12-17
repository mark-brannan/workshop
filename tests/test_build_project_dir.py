"""A bare slug names the project in the checkout the shell is in, before the installed one."""
from shop import build


def test_bare_slug_prefers_cwd_checkout(tmp_path, monkeypatch):
    proj = tmp_path / "projects" / "demo"
    proj.mkdir(parents=True)
    (proj / "model.scad").write_text("cube(1);\n")
    monkeypatch.chdir(tmp_path)
    assert build._project_dir("demo") == proj


def test_bare_slug_falls_back_to_installed_root(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    slug = next(p.name for p in sorted((build.ROOT / "projects").iterdir()) if build._has_model(p))
    assert build._project_dir(slug) == build.ROOT / "projects" / slug


def test_unknown_slug_is_none(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    assert build._project_dir("no-such-project") is None
