"""What a CI run builds and tests for a given change (scripts/ci_projects.py)."""

import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("ci_projects", ROOT / "scripts" / "ci_projects.py")
ci = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ci)


@pytest.fixture
def repo(tmp_path):
    files = {
        "projects/box/model.scad": "cube(1);",
        "projects/box/test_model_scad.py": "",
        "projects/lid/model.scad": "use <../box/model.scad>\n",
        "projects/clip/model.scad": 'include <../lid/model.scad>\n',
        "projects/reader/model.scad": "cube(2);",
        "projects/reader/test_model_scad.py": 'S = HERE.parent / "box" / "model.scad"',
        "projects/alone/model.scad": "boxes = 3; // box",
        "projects/gas/a/model.scad": "cube(3);",
        "projects/gas/b/model.scad": "cube(4);",
        "projects/py/model.py": "",
        "projects/notes/README.md": "",
        "plates/one.plate": "projects/box/out/box_scad.stl\n",
        "plates/two.plate": "",
    }
    for name, text in files.items():
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_text(text)
    return tmp_path


@pytest.mark.parametrize("changed, projects", [
    (["projects/alone/model.scad"], ["alone"]),
    (["projects/box/model.scad"], ["box", "clip", "lid", "reader"]),  # named by lid and reader; clip names lid
    (["projects/gas/b/model.scad"], ["gas/b"]),
    (["projects/gas/common.scad"], ["gas/a", "gas/b"]),
    (["projects/alone/README.md", "projects/box/prints/log.json", "projects/box/out/printed/x.3mf"], []),
    (["projects/removed/model.scad", "projects/notes/a.png", "projects/README-ab.md", "equipment.md"], []),
    (["tests/test_x.py"], []),
])
def test_a_change_selects_its_projects_and_those_that_name_them(repo, changed, projects):
    assert ci.select(changed, repo) == ([f"projects/{p}" for p in projects], [])


def test_a_changed_plate_is_built(repo):
    assert ci.select(["plates/two.plate"], repo) == ([], ["plates/two.plate"])


@pytest.mark.parametrize("shared", ["src/shop/scad.py", "scripts/install-openscad-linux", "uv.lock", ".github/workflows/build.yml"])
def test_shared_code_selects_the_representative_projects_never_nothing(shared):
    projects, plates = ci.select([shared])
    assert set(ci.REPRESENTATIVE) <= set(projects) < set(ci.all_projects())
    assert "projects/symphony-head-mirror" in projects  # no OpenSCAD in it: always cheap enough
    assert plates == ci.all_plates()


def test_the_representative_projects_have_a_model_and_a_test():
    for p in ci.REPRESENTATIVE:
        assert (ROOT / p / "model.scad").is_file() and list((ROOT / p).glob("test_*.py")), p
