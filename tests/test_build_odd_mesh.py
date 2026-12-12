"""An odd mesh costs one "check skipped" line per failing mesh check, never the build."""

import shutil
from pathlib import Path

import pytest
import shapely.errors

from shop import build, debris, footing, hanging, overhang, solid, thinwall

ODD = Path(__file__).resolve().parent / "fixtures" / "odd-open-triangle.stl"   # one face: not a closed solid
CHECKS = {"solid": solid, "footing": footing, "overhang": overhang, "hanging": hanging, "thinwall": thinwall, "debris": debris}


def _raises(stl):
    raise shapely.errors.GEOSException("TopologyException: side location conflict")


def test_the_odd_mesh_itself_is_read_by_every_check():
    assert any("not a closed solid" in w for w in build._mesh_warnings(ODD))


@pytest.mark.parametrize("name", CHECKS)
def test_a_check_that_raises_costs_one_line(name, monkeypatch):
    monkeypatch.setattr(CHECKS[name], "warnings", _raises)
    skipped = [w for w in build._mesh_warnings(ODD) if "check skipped" in w]
    assert skipped == [f"{name} check skipped: GEOSException: TopologyException: side location conflict"]


def test_shop_build_finishes_when_every_check_raises(tmp_path, monkeypatch, capsys):
    for c in CHECKS.values():
        monkeypatch.setattr(c, "warnings", _raises)
    proj = tmp_path / "odd"
    (proj / "out").mkdir(parents=True)
    shutil.copy(ODD, proj / "out" / "odd_scad.stl")
    assert build.build_project(proj) == 0
    printed = capsys.readouterr().out
    assert [n for n in CHECKS if f"WARNING odd_scad.stl: {n} check skipped" in printed] == list(CHECKS)
