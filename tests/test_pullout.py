"""shop.pullout, and its relations against published pull-out tests."""

import json
import math

import pytest

from shop.formulas import screw
from shop.formulas.materials import DATA, material
from shop.pullout import check_pull, main, text
from shop.strength import Profile

SOLID = Profile("solid", 6, 2.67, 1.0)
PULLS = json.loads((DATA / "pull_tests.json").read_text())
WORKED = [t for t in PULLS["tests"] if "length" in t]


def of(kind):
    return [pytest.param(t, id=t["what"]) for t in WORKED if t["relation"] == kind]


@pytest.mark.parametrize("t", of("strip_out_force"))
def test_a_measured_screw_lies_between_the_two_readings(t):
    s = t["tensile"][0]
    half = screw.strip_out_force_half(t["diameter"], t["length"], s / math.sqrt(3))
    assert half < t["measured"] < screw.strip_out_force(t["pitch_diameter"], t["length"], s)


@pytest.mark.parametrize("t", of("insert_pull_out"))
def test_a_measured_insert_lies_between_the_least_share_and_the_whole(t):
    moist, dry = (screw.insert_pull_out(t["diameter"], t["length"], s) for s in t["tensile"])
    assert round(t["measured"] / dry, 2) >= screw.INSERT_SHARE and t["measured"] < moist


def test_printed_petg_held_a_little_under_the_relations():
    shares = [t["measured"] / t["calculated"] for t in PULLS["tests"] if "calculated" in t]
    assert len(shares) == 2 and all(0.75 < s < 0.9 for s in shares)


def test_every_pull_test_is_sourced():
    urls = {p["url"] for p in PULLS["provenance"]}
    assert all(set(t["source"]) <= urls and t["where"] for t in PULLS["tests"])


def test_a_screw_by_hand():
    r = check_pull("m3", 3, 6, "ASA", hole=2.5, profile=SOLID)
    a = material("ASA")["tensile_strength_along"]             # up through the layers: the thread cuts across them
    assert r.grip == pytest.approx((a.low / math.sqrt(3) * math.pi * 3 * 6 / 2, a.high / math.sqrt(3) * math.pi * 2.5 * 6))
    assert r.boss is None and r.first == "thread" and "boss" not in text(r)
    wide = check_pull("m3", 3, 6, "ASA", hole=2.5, pitch_diameter=2.675, profile=SOLID)
    assert wide.grip[1] == pytest.approx(r.grip[1] * 2.675 / 2.5)


def test_the_print_pose_picks_the_strength():
    up, flat, slant = (check_pull("m3", 3, 6, "ASA-CF", hole=2.5, boss=8, angle=a, profile=SOLID) for a in (0, 90, 45))
    m = material("ASA-CF")
    along, across = m["tensile_strength_along"], m["tensile_strength_across"]
    ring = math.pi / 4 * (8**2 - 2.5**2)
    assert (up.boss.value, flat.boss.value) == pytest.approx((across.value * ring, along.value * ring))
    assert flat.grip[1] / up.grip[1] == pytest.approx(across.high / along.high)
    assert slant.grip[0] == pytest.approx(flat.grip[0])       # a slanted hole's cautious end is the weaker direction
    assert "up through" in text(up) and "along the layers" in text(flat) and "45° off" in text(slant)


def test_what_lets_go_first_turns_on_the_boss():
    got = [check_pull("m3", 3, 3, "ASA", hole=2.5, boss=b, profile=SOLID).first for b in (3.2, 5.5, 9)]
    assert got == ["boss", "either", "thread"]


def test_a_fat_boss_counts_its_core_at_its_infill():
    solid, printed = (check_pull("m3", 3, 6, "ASA", hole=3, boss=16, profile=p).boss.value for p in (SOLID, "asa"))
    ring, core = 16**2 - 3**2, (16 - 2 * 2.67) ** 2 - (3 + 2 * 2.67) ** 2
    assert printed / solid == pytest.approx(1 - 0.8 * core / ring)
    thin = [check_pull("m3", 3, 6, "ASA", hole=3, boss=8, profile=p).boss.value for p in (SOLID, "asa")]
    assert thin[0] == thin[1]                                  # walls meet: no core


def test_an_insert_is_a_wide_range_and_warns_of_thin_walls():
    r = check_pull("m3 insert", 4.6, 4, "ASA", insert=True, hole=4, boss=8)
    assert r.grip[0] < 0.26 * r.grip[1] and r.what == "insert" and "insert pulls out" in text(r)
    assert not any("walls round" in n for n in r.notes)        # asa: 2.7 mm of walls
    assert any("walls round" in n for n in check_pull("m3 insert", 4.6, 4, "ASA-CF", insert=True).notes)


def test_each_material_prints_with_its_own_walls():
    got = [check_pull("m3", 3, 6, m, hole=2.5) for m in ("ASA", "ASA-CF", "ABS")]
    assert [r.profile.name for r in got] == ["asa", "asa-cf", "asa"] and "asa-cf profile" in text(got[1])


@pytest.mark.parametrize("bad", [dict(boss=6), dict(boss=2.9, hole=2.5)])
def test_a_boss_that_cannot_be_says_so(bad):
    with pytest.raises(ValueError, match="boss"):
        check_pull("m3", 3, 6, **bad)


def test_shop_pull_prints_and_refuses(capsys):
    from shop.cli import main as shop

    assert shop(["pull", "3", "6", "asa-cf", "--hole", "2.5", "--boss", "6", "--flat"]) == 0
    out = capsys.readouterr().out
    assert "ASA-CF" in out and "boss tears off" in out and "along the layers" in out and "try it" in out
    assert main(["4.6", "4", "--insert"]) == 0
    assert [main(a) for a in ([], ["3"], ["3", "6", "oak"], ["3", "x"], ["3", "6", "--hole"], ["3", "0"])] == [2] * 6
