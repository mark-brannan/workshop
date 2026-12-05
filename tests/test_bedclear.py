"""shop bed-clear: only a plain CLEAR passes; everything else fails closed."""

import json
import subprocess
from pathlib import Path

import pytest

from shop import bedclear as bc


@pytest.mark.parametrize(("line", "state", "reason"), [
    ("CLEAR", bc.CLEAR, ""),
    ("clear.", bc.CLEAR, ""),
    ("NOT CLEAR: printed parts centre right", bc.NOT_CLEAR, "printed parts centre right"),
    ("UNSURE: a hook-shaped object at the back edge", bc.UNSURE, "a hook-shaped object at the back edge"),
    ("CLEAR, apart from a small part at the left", bc.UNSURE, None),  # a hedged CLEAR is not clear
    ("The plate looks empty to me", bc.UNSURE, None),
    ("", bc.UNSURE, "the model gave no answer"),
])
def test_verdict_reads_the_line_and_fails_closed(line, state, reason):
    v = bc.verdict(line, 0.002)
    assert v.state == state and v.clear == (state == bc.CLEAR) and v.cost == 0.002
    if reason is not None:
        assert v.reason == reason


def stub(monkeypatch, stdout="", raises=None):
    def run(cmd, **kw):
        if raises:
            raise raises
        return subprocess.CompletedProcess(cmd, 0, stdout, "")
    monkeypatch.setattr(bc.subprocess, "run", run)


def answer(text: str, cost: float = 0.003) -> str:
    return json.dumps({"result": text, "total_cost_usd": cost})


@pytest.mark.parametrize(("stdout", "code"), [
    (answer("CLEAR"), 0),
    (answer("NOT CLEAR: spaghetti mid-plate"), 1),
    (answer("UNSURE: glare"), 2),
    ("not json", 2),
])
def test_exit_code_is_zero_only_on_clear(monkeypatch, tmp_path, capsys, stdout, code):
    frame = tmp_path / "f.jpg"
    frame.write_bytes(b"\xff\xd8")
    stub(monkeypatch, stdout)
    assert bc.main([str(frame)]) == code
    assert capsys.readouterr().out.startswith("bed ")


def test_no_frame_and_a_hung_model_are_not_clear(monkeypatch, tmp_path):
    stub(monkeypatch, raises=subprocess.TimeoutExpired("claude", 180))
    assert bc.check(tmp_path / "missing.jpg").state == bc.UNSURE
    frame = tmp_path / "f.jpg"
    frame.write_bytes(b"\xff\xd8")
    assert bc.check(frame).state == bc.UNSURE


def test_look_asks_about_the_named_image_from_an_empty_folder(monkeypatch, tmp_path):
    seen = {}

    def run(cmd, **kw):
        seen["cmd"], seen["cwd"], seen["there"] = cmd, Path(kw["cwd"]), list(Path(kw["cwd"]).iterdir())
        return subprocess.CompletedProcess(cmd, 0, answer("OK", 0.001), "")
    monkeypatch.setattr(bc.subprocess, "run", run)
    frame = tmp_path / "f.jpg"
    frame.write_bytes(b"\xff\xd8")
    (tmp_path / ".claude").mkdir()  # settings beside the image must never be the model call's project
    assert bc.look(frame, "is it lit?") == ("OK", 0.001)
    assert seen["cmd"][-1] == f"Read the image {frame.resolve()}: is it lit?"
    assert seen["there"] == [] and tmp_path.resolve() not in (seen["cwd"].resolve(), *seen["cwd"].resolve().parents)


def test_grab_writes_only_a_jpeg(monkeypatch, tmp_path):
    stub(monkeypatch, stdout=b"\xff\xd8jpeg")
    assert bc.grab(tmp_path / "a" / "f.jpg") and (tmp_path / "a" / "f.jpg").read_bytes() == b"\xff\xd8jpeg"
    stub(monkeypatch, stdout=b"")  # no still came: nothing written, and the bed is not clear
    assert not bc.grab(tmp_path / "g.jpg") and not (tmp_path / "g.jpg").exists()
    monkeypatch.setattr(bc, "FRAMES", tmp_path)
    v, frame, _ = bc.live()
    assert v.state == bc.UNSURE and frame is None and bc.CAMERA in v.reason


def test_no_argument_grabs_live_and_names_the_frame_and_view(monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(bc, "live", lambda model=bc.MODEL: (bc.Verdict(bc.CLEAR), tmp_path / "bed.jpg", bc.Verdict(bc.CLEAR, "matches")))
    assert bc.main([]) == 0
    out = capsys.readouterr().out.splitlines()
    assert out == ["free CLEAR: matches", "bed CLEAR  (look $0.0000)", f"frame {tmp_path / 'bed.jpg'}", f"camera {bc.CAMERA}"]


def plate(path, objects=(), shade=30, seed=0):
    """A synthetic dark plate frame (1920x1080) with noise, and bright squares where objects stand."""
    import numpy as np
    from PIL import Image

    rng = np.random.default_rng(seed)
    a = np.clip(shade + rng.normal(0, 3, (1080, 1920)), 0, 255)
    a[:300] = 90  # the wall and gantry above the plate
    for x, y, size, level in objects:
        a[y:y + size, x:x + size] = level
    Image.fromarray(a.astype("uint8")).save(path, quality=90)
    return path


def test_free_look_matches_a_clear_plate_and_finds_a_small_part(tmp_path):
    from shop import clearview

    ref = plate(tmp_path / "ref.jpg", seed=1)
    assert not clearview.compare(ref, plate(tmp_path / "same.jpg", seed=2), top=0.3).differs  # noise alone
    assert not clearview.compare(ref, plate(tmp_path / "bright.jpg", shade=36, seed=3), top=0.3).differs  # exposure shift
    f = clearview.compare(ref, plate(tmp_path / "part.jpg", [(1000, 700, 16, 200)], seed=4), top=0.3)
    assert f.differs and abs(f.where[0] - 1008) < 20 and abs(f.where[1] - 708) < 20
    above = plate(tmp_path / "head.jpg", [(1500, 100, 80, 220)], seed=5)  # a toolhead parked above the plate
    assert not clearview.compare(ref, above, top=0.3).differs


def test_free_verdicts_never_pass_more_than_the_model(monkeypatch, tmp_path):
    monkeypatch.setattr(bc, "REFS", tmp_path / "ref")
    frame = plate(tmp_path / "f.jpg", [(1000, 800, 20, 220)])
    assert bc.free(frame, None).state == bc.UNSURE  # Z unknown
    assert bc.free(frame, (121.8, True)).state == bc.UNSURE  # no reference yet
    bc.record(plate(tmp_path / "clear.jpg"), (121.8, True))
    assert bc.reference((122.0, True)) is not None and bc.reference((122.2, True)) is None  # within 0.3 mm
    assert bc.reference((121.8, False)) is None  # light off is another picture
    cheap = bc.free(frame, (121.8, True))
    assert cheap.state == bc.UNSURE and cheap.reason.startswith("differs")
    assert bc.combine(bc.Verdict(bc.CLEAR), cheap).state == bc.UNSURE  # a difference downgrades the model's CLEAR
    assert bc.combine(bc.Verdict(bc.NOT_CLEAR, "parts"), cheap).state == bc.NOT_CLEAR
    assert bc.combine(bc.Verdict(bc.CLEAR), bc.free(frame, None)).state == bc.CLEAR  # no reference: the model stands
