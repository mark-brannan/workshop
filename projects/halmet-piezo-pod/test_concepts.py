"""The concept study: every part one closed solid that prints as posed, nothing overlapping, and the buzzer in the open."""
import numpy as np
import pytest
from build123d import Pos, Rot

import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("halmet_piezo_concepts", Path(__file__).with_name("concepts.py"))
K = importlib.util.module_from_spec(_spec)
import sys  # noqa: E402

sys.modules[_spec.name] = K      # dataclasses look their module up while it loads
_spec.loader.exec_module(K)

ALL = {c.key: c for c in K.concepts()}
KEYS = pytest.mark.parametrize("key", list(ALL))


def overlap(a, b) -> float:
    q = a & b
    return 0.0 if q is None else sum(s.volume for s in q.solids())


def solids(c):
    return {**{q.name: q.solid for q in c.parts}, "buzzer": c.buzzer * K.buzzer(), "board": K.board(c.board_y)}


@KEYS
def test_each_part_is_one_closed_solid(key):
    for q in ALL[key].parts:
        assert len(q.solid.solids()) == 1, q.name
        assert K.mesh(q.solid).is_watertight, q.name


@KEYS
def test_nothing_overlaps(key):
    s = list(solids(ALL[key]).items())
    for i, (n, a) in enumerate(s):
        for m, b in s[i + 1:]:
            assert overlap(a, b) < 0.01, (n, m)


@KEYS
def test_no_flat_overhang_wider_than_a_cable_hole(key):
    """In the print pose, a face leaning past 47 degrees is a small hole's crown, a tie staple's 5 mm roof or the 0.8
    bevel round a foot; nothing else."""
    for q in ALL[key].parts:
        m = K.print_pose(q)
        bad = K.overhangs(m) & (m.triangles_center[:, 2] > 0.9)
        if not bad.any():
            continue
        for g in m.submesh([np.where(bad)[0]], append=True, repair=False).split(only_watertight=False):
            assert sorted(g.extents[:2])[0] <= 5.01 and g.area < 16, (q.name, g.bounds.round(1).tolist())


@pytest.mark.parametrize("key,part,pivot,sign", [("A", "cover", (1.5, 23.5), 1), ("B", "cover", (1.5, 33.6), 1), ("C", "front", (29, 19), -1)])
def test_the_cover_tilts_off(key, part, pivot, sign):
    """Hook side first, as a hand does it: at each angle some small shift, up to 2 mm out and 2 mm up, clears the base."""
    s = solids(ALL[key])
    for a in (2, 5, 10, 20):
        turned = Rot(sign * a, 0, 0) * Pos(0, -pivot[0], -pivot[1]) * s[part]
        tries = (overlap(Pos(0, pivot[0] + sign * dy, pivot[1] + dz) * turned, s["base"]) for dz in (0, 0.5, 1, 2) for dy in (0, 1, 2))
        assert any(v < 0.5 for v in tries), a


@pytest.mark.parametrize("key", ["A", "B"])
def test_the_buzzer_comes_off_with_the_cover_on(key):
    """A 7 mm driver shaft reaches both ear screws, and the buzzer pulls straight off, with every printed part in place."""
    c = ALL[key]
    parts = [q.solid for q in c.parts]
    for sx in (-1, 1):
        shaft = c.buzzer * K.rod((sx * K.p.ear_pitch / 2, 0, K.p.ear_t + 0.1), (sx * K.p.ear_pitch / 2, 0, 80), 3.5)
        assert all(overlap(shaft, q) < 0.01 for q in parts)
    for d in (2, 8, 20):
        assert all(overlap(c.buzzer * Pos(0, 0, d) * K.buzzer(), q) < 0.01 for q in parts)


def test_c_posts_sit_on_the_ears_so_two_screws_free_cap_and_buzzer():
    cap = next(q for q in ALL["C"].parts if q.name == "cap").solid
    ears = ALL["C"].buzzer * K.buzzer()
    assert overlap(cap, ears) < 0.01 and overlap(Pos(0, 0, -0.2) * cap, ears) > 5


def test_a_and_b_leave_the_side_more_open_than_todays_box_and_c_does_not():
    seen = {k: o["side"] for k, *_, o in K.numbers()}
    assert seen["A"] > 1.5 * seen["today"] and seen["B"] > 1.5 * seen["today"]
    assert seen["C"] < seen["today"]


def test_the_view_has_a_tab_for_each_concept_and_one_for_today(tmp_path, monkeypatch):
    monkeypatch.setattr(K, "VIEW", tmp_path / "v.html")
    html = K.view().read_text()
    assert all(f'"name": "{c.name}"' in html for c in ALL.values()) and "today's box" in html
