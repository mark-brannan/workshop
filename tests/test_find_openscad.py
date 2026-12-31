"""Which OpenSCAD the lookup picks."""

from pathlib import Path

import pytest

from shop import scad


@pytest.fixture
def bare_path(monkeypatch):
    monkeypatch.delenv("OPENSCAD", raising=False)
    monkeypatch.setattr(scad.shutil, "which", lambda _: None)


def test_user_bin_is_found_when_path_lacks_it(bare_path, monkeypatch, tmp_path):
    exe = tmp_path / "openscad"
    exe.touch()
    monkeypatch.setattr(scad, "CANDIDATES", (exe, *scad.CANDIDATES[1:]))
    assert scad.find_openscad() == exe


def test_user_bin_comes_first_and_no_windows_exe_is_a_candidate():
    assert scad.CANDIDATES[0] == Path.home() / ".local/bin/openscad"
    assert not [c for c in scad.CANDIDATES if c.suffix == ".exe"]


def test_missing_names_the_install_script(bare_path, monkeypatch):
    monkeypatch.setattr(scad, "CANDIDATES", ())
    with pytest.raises(FileNotFoundError, match="install-openscad-linux"):
        scad.OpenSCAD()
