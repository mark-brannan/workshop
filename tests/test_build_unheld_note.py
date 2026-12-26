"""A project whose tests seat one part on another and never check that it is held gets one note from ``shop build``."""

import pytest

from shop import build

SEATS = "assert seated_overlap(tmp_path, box, lid, PLACE) < 0.01\n"
HOLDS = "h = check_held('lid', lid, {'box': box})\n"


def _built(tmp_path, capsys, files: dict[str, bytes]) -> list[str]:
    proj = tmp_path / "boxed"
    proj.mkdir()
    for name, data in files.items():
        (proj / name).write_bytes(data)
    assert build.build_project(proj) == 0
    return [line for line in capsys.readouterr().out.splitlines() if "check_held" in line]


def test_seated_and_never_held_gets_one_line(tmp_path, capsys):
    (line,) = _built(tmp_path, capsys, {"test_model.py": SEATS.encode()})
    assert "projects/k2-nozzle-wiper/test_held.py" in line


@pytest.mark.parametrize("files", [
    {},
    {"test_model.py": b"assert True\n"},
    {"test_model.py": SEATS.encode(), "test_held.py": HOLDS.encode()},
    {"test_model.py": b"\xff\xfe not text"},
], ids=["no test file", "nothing seated", "held", "unreadable"])
def test_no_note(tmp_path, capsys, files):
    assert _built(tmp_path, capsys, files) == []
