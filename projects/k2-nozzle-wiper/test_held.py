"""Which way each printed pair comes off, by the form-closure check (shop.held), on the meshes test_bare.py builds.

What the README says by hand, from the same models:
- the brush holder "goes on and off along" both cleats' leans, up and out at 45°; "Sideways, the heads stop it";
- the S on its dovetail "comes off only along Y", with "0.4 of play" chute-ward;
- the S on the cleat option "lifts straight off, only gravity and friction holding it". The check finds straight up
  blocked, and the way off up and chute-ward, along the cleat's 45° (test_the_s_on_the_cleat_...).
"""
import shutil
import subprocess
from pathlib import Path

import numpy as np
import pytest
import trimesh

from shop.contact import as_solid, overlap
from shop.held import check_held, format_held

HERE = Path(__file__).parent
pytestmark = pytest.mark.skipif(shutil.which("openscad") is None, reason="no openscad on this box")

# the installed frame: +X outward from the chute, +Y toward the back of the chamber, Z up; the nozzle wipes along X
LOADS = {"gravity": (0, 0, -1), "wipe outward": (1, 0, 0), "wipe chute-ward": (-1, 0, 0)}


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    """Each body once, in the place it is used: part-bare.scad draws every piece installed."""
    d, made = tmp_path_factory.mktemp("held"), {}

    def get(name, *defines):
        if name not in made:
            out = d / f"{name}.stl"
            subprocess.run(["openscad", "-q", "--backend=manifold", *[a for x in defines for a in ("-D", x)], "-o", str(out),
                            str(HERE / "part-bare.scad")], check=True)
            made[name] = trimesh.load(out)
        return made[name]
    return get


@pytest.fixture(scope="module")
def mount(built):
    return built("mount", 'piece="mount"')


@pytest.fixture(scope="module")
def holder(built):
    return built("holder", 'piece="brush"')


def names(ways):
    return {w.name for w in ways}


def test_the_brush_holder_on_the_two_cleats_comes_off_up_and_out_or_along(mount, holder):
    h = check_held("brush-holder", holder, {"bare-mount": mount}, loads=LOADS,
                   rocks={"the upper cleat's top edge": ((5, 0, -1.1), (0, 1, 0))})
    print("\n" + format_held(h))
    assert names(h.free) == {"+Y", "-Y", "+X+Z", "+X+Y+Z", "+X-Y+Z"} and not h.seated
    assert h.play < 0.001                                              # no slip is drawn
    assert h.way("+X+Z").unhooked == pytest.approx(3 * 2 ** 0.5, abs=0.1)   # off the cleats' 3.0 of overlap
    assert [x.verdict for x in h.loads] == ["blocked", "friction", "blocked"]
    assert h.loads[1].nearest.name == "+X+Z" and h.loads[1].angle == 45
    (roll,) = h.rocks
    assert roll.plus < 0.1 and roll.minus < 0.1                          # test_bare's _roll, either way


def test_the_screws_heads_leave_the_holder_one_way_off(built, mount, holder):
    h = check_held("brush-holder", holder, {"bare-mount": mount, "m3-heads": built("heads", "screw_heads=true")}, loads=LOADS)
    print("\n" + format_held(h))
    assert names(h.free) == {"+X+Z"}
    assert h.way("+Y").body == "m3-heads" and h.way("+Y").play == pytest.approx(0.2, abs=0.01)


def test_the_s_on_its_dovetail_comes_off_along_y_only(built, mount):
    h = check_held("s-spring", built("s", 'piece="spring"'), {"bare-mount": mount}, loads=LOADS)
    print("\n" + format_held(h))
    assert names(h.free) == {"+Y", "-Y"}
    assert h.way("-X").play == pytest.approx(0.4, abs=0.01)              # the README's number
    assert {x.verdict for x in h.loads} == {"blocked"}


def test_the_s_on_the_cleat_comes_off_up_and_chute_ward_once_its_slip_is_taken_up(built):
    cleat = 'spring_joint="cleat"'
    s, m = built("cleat-s", 'piece="spring"', cleat), built("cleat-mount", 'piece="mount"', cleat)
    h = check_held("s-spring (cleat)", s, {"bare-mount (cleat)": m}, loads=LOADS)
    print("\n" + format_held(h))
    assert names(h.free) == {"+Y", "-Y", "-X+Z", "-X+Y+Z", "-X-Y+Z"}
    assert h.way("+Z").play == pytest.approx(0.2, abs=0.01)              # straight up it is caught
    off = h.way("-X+Z")
    assert off.after is not None and off.unhooked < 3.5
    assert h.loads[2].verdict == "friction" and h.loads[2].angle == 45   # the wipe's pull chute-ward

    # the same path by the kernel's volumes: shifted within its play, then out along the lean, touching nothing
    part, body = as_solid("s", s), as_solid("mount", m)
    first = np.array(next(w.direction for w in h.ways if w.name == off.after[0])) * (off.after[1] - 0.01)
    assert overlap(part.shifted(first), body) < 0.001
    assert all(overlap(part.shifted(first + t * np.array(off.direction)), body) < 0.001 for t in np.arange(0, 13, 0.1))
    assert overlap(part.shifted((0, 0, 0.5)), body) > 1
