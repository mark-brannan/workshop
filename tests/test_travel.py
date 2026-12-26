"""The travel sweep, on joints whose first contact is known by how they are drawn."""
from types import SimpleNamespace

import manifold3d as m3
import numpy as np
import pytest

from shop.travel import Hinge, Slide, check_travel, format_travel


def box(lo, hi, turn=0.0):
    m = m3.Manifold.cube(tuple(np.subtract(hi, lo))).translate(tuple(lo)).rotate((0, turn, 0)).to_mesh64()
    return SimpleNamespace(vertices=np.asarray(m.vert_properties)[:, :3], faces=np.asarray(m.tri_verts).astype(int))


FLAP = box((0, 0, -1), (30, 20, 1))              # 30 long, 2 thick, hinged at the origin
UP = (0, -1, 0)                                  # turning right-handed about -Y lifts its far end
LID = box((-5, -5, 15), (40, 25, 18))            # a ceiling 15 up; the flap's top corner, (30, 1), reaches it first
ANGLE = np.degrees(np.arcsin(15 / np.hypot(30, 1)) - np.arctan2(1, 30))


def test_a_flap_meets_a_wall_at_the_angle_it_must():
    t = check_travel("flap", FLAP, {"floor": box((-5, -5, -9), (40, 25, -7)), "lid": LID}, Hinge((0, 0, 0), UP, 0, 95))
    assert not t.clear and t.meets.body == "lid"
    assert t.meets.at == pytest.approx(ANGLE, abs=0.02) and t.clear_range == (0, t.meets.at)
    assert t.meets.volume_at == np.ceil(ANGLE) and t.meets.volume > 0
    assert len(t.shared) == 96 and all(not s for v, s in t.shared if v < ANGLE)


def test_a_flap_that_stops_short_has_its_whole_range_clear():
    t = check_travel("flap", FLAP, {"lid": LID}, Hinge((0, 0, 0), UP, 0, ANGLE - 0.2))
    assert t.clear and t.clear_range == (0, ANGLE - 0.2) and "clear the whole range" in format_travel(t)


def test_a_sheet_between_two_steps_is_met_not_stepped_past():
    """0.2 thick, met edge on by a flap 0.2 thick: at 30 out, both lie inside one 10° step."""
    t = check_travel("leaf", box((0, 0, -0.1), (30, 20, 0.1)), {"sheet": box((10, 0, -0.1), (40, 20, 0.1), turn=-45)},
                     Hinge((0, 0, 0), UP, 0, 90), step=10)
    assert not any(s for _, s in t.shared)          # no step sees it
    assert t.meets.at == pytest.approx(45 - 2 * np.degrees(np.arcsin(0.1 / 10)), abs=0.1)


def test_a_slide_meets_its_stop_at_the_distance_drawn():
    drawer, film = box((0, 0, 0), (10, 10, 10)), box((22.3, 0, 0), (22.301, 10, 10))
    t = check_travel("drawer", drawer, {"film": film}, Slide((1, 0, 0), 0, 20))
    assert t.meets.body == "film" and t.meets.at == pytest.approx(12.3, abs=0.001)
    assert check_travel("drawer", drawer, {"film": film}, Slide((1, 0, 0), 0, 12.3)).clear      # it arrives; it does not hit


def test_a_range_that_starts_in_contact_is_never_clear():
    t = check_travel("drawer", box((0, 0, 0), (10, 10, 10)), {"rail": box((9, 0, 0), (12, 10, 10))}, Slide((-1, 0, 0), 0, 5))
    assert t.meets.at == 0 and t.meets.volume == pytest.approx(100) and "never clear" in format_travel(t)


def test_the_pose_seats_the_part_first():
    drop = np.eye(4)
    drop[2, 3] = -5.0
    t = check_travel("drawer", box((0, 0, 0), (10, 10, 10)), {"step": box((15, 0, -5), (20, 10, -1))}, Slide((1, 0, 0), 0, 9), pose=drop)
    assert t.meets.at == pytest.approx(5)
    assert check_travel("drawer", box((0, 0, 0), (10, 10, 10)), {"step": box((15, 0, -5), (20, 10, -1))}, Slide((1, 0, 0), 0, 9)).clear


def test_the_report_reads_as_a_sentence():
    text = format_travel(check_travel("flap", FLAP, {"lid": LID}, Hinge((0, 0, 0), UP, 0, 95)))
    assert "travel: flap about its hinge (axis -Y through X 0.0, Z 0.0) · 0° to 95° · 1° steps" in text
    assert "clear 0° to 28.1° · meets lid at 28.1°" in text


def test_a_range_must_run_forward():
    with pytest.raises(ValueError, match="no range"):
        check_travel("flap", FLAP, {"lid": LID}, Hinge((0, 0, 0), UP, 10, 10))
