"""The K40 test DXFs: sizes, layers, and no cut drawn twice."""

import sys
from pathlib import Path

import ezdxf
import pytest
from ezdxf import bbox
from shop.scad import LIGHTBURN_LAYERS

sys.path.insert(0, str(Path(__file__).parent))

import kerf_focus as kf  # noqa: E402


def load(geometry, tmp_path):
    return ezdxf.readfile(kf.write_dxf(geometry, tmp_path / "t.dxf"))


def test_kerf_file(tmp_path):
    doc = load(kf.kerf_geometry(), tmp_path)
    msp = doc.modelspace()
    assert doc.header["$INSUNITS"] == 4
    for name in ("cut", "score"):
        assert doc.layers.get(name).rgb == LIGHTBURN_LAYERS[name]
    strip, comb = [e for e in msp if e.dxftype() == "LWPOLYLINE"]
    cuts = [e for e in msp if e.dxftype() == "LINE" and e.dxf.layer == "cut"]
    assert len(cuts) == kf.PIECES - 1  # one line between two pieces: a shared cut is made once
    assert sorted(c.dxf.start.x for c in cuts) == [kf.PIECE * i for i in range(1, kf.PIECES)]
    assert strip.closed and comb.closed
    assert bbox.extents([strip]).size.x == pytest.approx(kf.PIECES * kf.PIECE)
    floor = kf.COMB_Y + kf.COMB_H - kf.SLOT_DEPTH
    xs = sorted(p[0] for p in comb.get_points() if p[1] == floor)
    assert [b - a for a, b in zip(xs[::2], xs[1::2])] == pytest.approx(kf.SLOTS)


def test_focus_file(tmp_path):
    msp = load(kf.focus_geometry(), tmp_path).modelspace()
    assert {e.dxf.layer for e in msp} == {"score"}  # nothing here cuts
    size = bbox.extents(msp).size
    assert size.x < 160 and size.y < 25  # fits the offcut K40-CARD.md asks for
    marks = [e for e in msp if abs(e.dxf.end.y - e.dxf.start.y) == kf.MARK_LEN]
    assert sorted(e.dxf.start.x for e in marks) == [kf.MARK_PITCH * i for i in range(kf.MARKS)]


def test_build_writes_three_files(tmp_path):
    kf.main(tmp_path)
    assert sorted(p.name for p in tmp_path.iterdir()) == ["k40_focus.dxf", "k40_kerf.dxf", "k40_kerf_focus.png"]
