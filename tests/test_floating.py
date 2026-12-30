"""The g-code floating-island check: a file with a piece laid on air fails, a good one passes."""

import re
from pathlib import Path

import pytest

from shop import cli
from shop.floating import islands, warnings

ROOT = Path(__file__).resolve().parents[1]
H = 0.2


def layer(n: int, *paths: str) -> str:
    return f";LAYER_CHANGE\n;Z:{n * H:g}\n;HEIGHT:{H}\n;TYPE:Outer wall\n;WIDTH:0.45\n" + "\n".join(paths) + "\n"


def line(x0, x1, y) -> str:
    return f"G1 X{x0} Y{y} F9000\nG1 X{x1} Y{y} E.3"


POST = line(0, 10, 0)
FAR = line(0, 10, 20)       # 20 mm from the post, nothing under it


def gcode(*layers: str) -> str:
    return "M83\n;TYPE:Custom\nG1 X0 Y50 E5\n" + "".join(layers)


GOOD = gcode(layer(1, POST), layer(2, POST), layer(3, POST))
FLOATS = gcode(layer(1, POST), layer(2, POST), layer(3, POST, FAR), layer(4, POST, FAR))


@pytest.mark.parametrize("text, rc", [(GOOD, 0), (FLOATS, 1), ("G1 X10 Y0 E1\n", 2)],
                         ids=["good passes", "floating fails", "no layers is not a pass"])
def test_the_command_exits_by_what_it_finds(tmp_path, text, rc):
    f = tmp_path / "p.gcode"
    f.write_text(text)
    assert cli.main(["floating", str(f)]) == rc


def test_an_island_is_listed_once_where_it_starts():
    (i,) = islands(FLOATS.splitlines())
    assert (i["z"], i["x"][0] < 0 < 10 < i["x"][1], i["y"][0] < 20 < i["y"][1]) == (0.6, True, True)


def test_a_tip_that_starts_as_a_dot_is_listed_once_it_has_grown():
    dot = line(4.5, 5.5, 20)
    text = gcode(layer(1, POST), layer(2, POST), layer(3, POST, dot), layer(4, POST, FAR), layer(5, POST, FAR))
    assert [i["z"] for i in islands(text.splitlines())] == [0.8]


def test_a_build_says_a_file_it_cannot_read_was_not_checked(tmp_path):
    f = tmp_path / "p.gcode"
    f.write_text("G1 X10 Y0 E1\n")
    (w,) = warnings(f)
    assert "skipped" in w


def test_a_piece_that_steps_out_or_spans_from_its_neighbour_is_held():
    step = line(0, 10, 0.4)                                   # beside the post, touching it
    span = "G1 X10 Y0 F9000\nG1 X40 Y0 E1"                    # from the post's end out over air
    assert islands(gcode(layer(1, POST), layer(2, POST, step), layer(3, POST, span)).splitlines()) == []


@pytest.mark.parametrize("empty, held", [(1, True), (2, False)])
def test_a_breakaway_gap_of_one_layer_holds_and_a_wider_one_does_not(empty, held):
    top = 2 + empty + 1
    text = gcode(layer(1, POST, FAR), layer(2, POST, FAR), *(layer(n, POST) for n in range(3, top)), layer(top, POST, FAR))
    assert (islands(text.splitlines()) == []) is held


def test_two_parts_with_their_own_layer_heights_are_each_held_by_their_own():
    tall = "".join(f";LAYER_CHANGE\n;Z:{z:g}\n;HEIGHT:0.3\n;TYPE:Outer wall\n;WIDTH:0.45\n{FAR}\n" for z in (0.3, 0.6, 0.9))
    assert islands((gcode(*(layer(n, POST) for n in range(1, 5))) + tall).splitlines()) == []


def cut(path: Path, lo: float, hi: float) -> list[str]:
    """The layers of a g-code file with lo <= Z <= hi, on a floor the size of the bed."""
    floor = f";LAYER_CHANGE\n;Z:{lo - H:g}\n;HEIGHT:{H}\n;TYPE:Outer wall\n;WIDTH:350\n{line(0, 350, 175)}"
    blocks = path.read_text(errors="replace").split(";LAYER_CHANGE\n")[1:]
    return ["M83", *floor.splitlines()] + [ln for b in blocks if lo <= float(re.match(r";Z:([\d.]+)", b)[1]) <= hi
                      for ln in (";LAYER_CHANGE\n" + b).splitlines()]


def test_the_buffer_mounts_hook_tips_float_as_sliced_2026_12_08_and_not_once_they_had_fins():
    def at_tip(name):
        return [(round(i["length"]), i["x"]) for i in islands(cut(ROOT / "plates/out" / name, 43.0, 44.0)) if i["z"] == 43.6]

    assert at_tip("buffer-exhaust-asa.gcode") == [(10, (28.0, 38.0)), (10, (92.0, 102.0))]
    assert at_tip("buffer-mount-under-asa.gcode") == []


def test_a_real_part_that_printed_passes():
    assert warnings(ROOT / "plates/out/k2-wiper-tube-holder.gcode") == []
