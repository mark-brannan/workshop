"""shop.strength on plain bars, where the answer is known by hand."""

import math

import numpy as np
import pytest
import trimesh

from shop.formulas import snap
from shop.strength import Arm, Profile, check_arm, check_joint, main, text

SOLID = Profile("solid", 6, 2.67, 1.0)


def bar(length=30.0, width=8.0, thick=2.0, up=False):
    """A plain arm from x 0 to ``length`` (or up z), bending along y."""
    m = trimesh.creation.box((length, thick, width))
    m.apply_translation((length / 2, 0, 0))
    if up:
        m.apply_transform(trimesh.transformations.rotation_matrix(-math.pi / 2, (0, 1, 0)))
    tip = (0, 0, length) if up else (length, 0, 0)
    return m, Arm("bar", (0, 0, 0), tip, (0, 1, 0))


def test_a_plain_bar_gives_the_guides_strain_and_force():
    m, arm = bar()
    r = check_arm(m, arm, "ASA", SOLID, flex=1.0)
    assert r.strain == pytest.approx(snap.strain(1.0, 30, 2), rel=0.01)
    assert r.press == pytest.approx(snap.deflection_force(snap.strain(1.0, 30, 2), 30, 8 * 4 / 6, 2140), rel=0.01)
    assert r.where == "root" and r.layers == "along" and (r.governs.width, r.governs.thickness) == pytest.approx((8, 2))
    assert r.break_load.value == pytest.approx(61.5 * (8 * 4 / 6) / 30, rel=0.01)


@pytest.mark.parametrize("kind, end", [("half_thickness", (1.0, 8.0)), ("quarter_width", (2.0, 2.0))])
def test_cutting_a_tapered_arm_agrees_with_the_guides_tapers(kind, end):
    t1, w1 = end
    pts = [(x, y, z) for x, t, w in ((0, 2, 8), (30, t1, w1)) for y in (-t / 2, t / 2) for z in (-w / 2, w / 2)]
    r = check_arm(trimesh.convex.convex_hull(np.array(pts)), bar()[1], "ASA", SOLID, flex=1.0)
    assert r.strain == pytest.approx(snap.strain(1.0, 30, 2, taper=kind), rel=0.03)


def test_an_arm_standing_up_is_judged_across_its_layers_and_is_weaker():
    flat, up = (check_arm(*bar(up=u), "ASA", SOLID, flex=2.0) for u in (False, True))
    assert (flat.layers, up.layers) == ("along", "across")
    assert up.break_load.value < flat.break_load.value and up.once.value < flat.once.value
    assert (flat.verdict, up.verdict) == ("WITHIN", "WITHIN ONCE")
    assert "pulls them apart" in text(up) and "in-plane" in text(flat)


def test_a_slanted_arm_is_judged_between_the_two():
    m, _ = bar()
    turn = trimesh.transformations.rotation_matrix(-math.pi / 4, (0, 1, 0))
    m.apply_transform(turn)
    r = check_arm(m, Arm("slant", (0, 0, 0), tuple(turn[:3, 0] * 30), (0, 1, 0)), "ASA", SOLID, flex=0.8)
    assert r.layers == "between" and r.angle == pytest.approx(45)
    assert 51.0 < r.break_load.value * 30 / (8 * 4 / 6) < 61.5
    assert r.once.low == 0.0083        # its cautious end is the across-layer figure


def test_a_section_over_two_walls_is_a_shell_round_infill():
    prof = Profile.load("asa")
    assert (prof.walls, prof.infill) == (6, 0.2) and prof.wall == pytest.approx(2.67)
    (thin, a), (thick, b) = bar(thick=5.0), bar(thick=10.0, width=10.0)
    assert check_arm(thin, a, "ASA", prof).governs.solid
    g = check_arm(thick, b, "ASA", prof).governs
    core = 10 - 2 * 2.67
    assert not g.solid and g.inertia == pytest.approx((10**4 - 0.8 * core**4) / 12, rel=1e-3)
    assert "infill" in text(check_arm(thick, b, "ASA", prof))


def test_the_verdict_steps_up_with_the_flex():
    m, arm = bar()
    got = [check_arm(m, arm, "ASA", SOLID, flex=f).verdict for f in (0.5, 4.0, 5.0, 8.0)]
    assert got == ["WITHIN", "WITHIN ONCE", "UNSURE", "OVER"]


def test_corners_walls_and_snap_angles_reach_the_report():
    m, arm = bar()
    a = Arm(arm.name, arm.root, arm.tip, arm.bend, fillet=0, base="plate")
    r = check_arm(m, a, "ASA", SOLID, flex=1.0, lead=30, ret=90)
    assert r.corner == 2.94 and any("square corner" in n for n in r.notes)
    assert r.q == pytest.approx(1.06) and r.strain == pytest.approx(snap.strain(1.0, 30, 2, q=1.06), rel=0.01)
    assert r.push_in.value == pytest.approx(snap.axial_force(r.press, 30, 0.55)) and math.isinf(r.pull_out.value)
    assert "pull out locks" in text(r)


def test_a_joint_that_climbs_out_is_held_by_its_weight_alone():
    m, arm = bar()
    hook = check_arm(m, arm, "ASA", SOLID)
    free, shut = (check_joint("cleat", [hook], 45, 3.0, 0.1, opens_freely=o) for o in (True, False))
    assert free.free_pull.value == pytest.approx(0.1 * 1.55 / 0.45) and free.locks_at == pytest.approx(1)
    assert "weight and friction, not strength" in text(free) and "friction" in free.sensitive_to
    assert shut.held_pull.value > 50 * free.free_pull.value and "GOVERNS: the bar" in text(shut)


def test_a_misplaced_arm_says_so():
    m, _ = bar()
    with pytest.raises(ValueError, match="nothing to cut"):
        check_arm(m, Arm("lost", (60, 0, 0), (90, 0, 0), (0, 1, 0)), "ASA", SOLID)


def test_shop_snap_prints_both_ways(capsys):
    assert main(["25", "3", "10", "1.2", "asa", "--lead", "30"]) == 0
    out = capsys.readouterr().out
    assert "0.9 %" in out and "lying along" in out and "standing up" in out and "push in" in out
    assert main(["25"]) == 2 and main(["25", "3", "10", "1", "oak"]) == 2
