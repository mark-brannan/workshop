"""A named 3D view that no build draws any more is deleted, never left showing an old design beside the fresh one."""

import os
import time

from shop import build


def _proj(tmp_path, main_age, named_age):
    out = tmp_path / "wiper" / "out"
    out.mkdir(parents=True)
    now = time.time()
    for name, age in (("wiper_3d.html", main_age), ("wiper_outlets_3d.html", named_age)):
        (out / name).write_text("<html>view</html>")
        os.utime(out / name, (now - age, now - age))
    return out, now


def test_a_named_view_the_build_did_not_draw_is_removed(tmp_path, capsys):
    out, now = _proj(tmp_path, main_age=0, named_age=3600)
    build._drop_orphan_views(out.parent, "wiper", now - 60)
    assert not (out / "wiper_outlets_3d.html").exists() and (out / "wiper_3d.html").exists()
    assert "removed wiper_outlets_3d.html" in capsys.readouterr().out


def test_a_named_view_drawn_this_build_stays(tmp_path):
    out, now = _proj(tmp_path, main_age=0, named_age=0)
    build._drop_orphan_views(out.parent, "wiper", now - 60)
    assert (out / "wiper_outlets_3d.html").exists()


def test_nothing_is_removed_when_the_build_drew_no_view(tmp_path):
    out, now = _proj(tmp_path, main_age=3600, named_age=3600)   # no OpenSCAD on the box, or the build failed
    build._drop_orphan_views(out.parent, "wiper", now - 60)
    assert (out / "wiper_outlets_3d.html").exists()
