import base64
import json
import re

import numpy as np
import trimesh

from shop.viewer import Body, browser_url, plate_viewer, write_viewer


def _data(html: str) -> dict:
    return json.loads(re.search(r"const D = (\{.*?\});\n", html).group(1))


def test_meshes_round_trip_through_the_page(tmp_path):
    box, ball = trimesh.creation.box((10, 20, 30)), trimesh.creation.icosphere()
    out = write_viewer(tmp_path / "v.html", "t", [Body("box", box), Body("ball", ball, "#123456", ghost=True)],
                       views={"close": ((0, 0, 0), (5, 5, 5))})
    d = _data(out.read_text())
    v = np.frombuffer(base64.b64decode(d["bodies"][0]["v"]), "<f4").reshape(-1, 3)
    f = np.frombuffer(base64.b64decode(d["bodies"][0]["f"]), "<u4").reshape(-1, 3)
    assert np.allclose(v, box.vertices) and (f == box.faces).all()
    assert d["bodies"][1]["ghost"] and d["bodies"][1]["color"] == "#123456"
    assert d["bodies"][0]["ghost"]          # an assembly preview opens see-through by default
    solid = _data(write_viewer(tmp_path / "s.html", "t", [Body("box", box, ghost=False)]).read_text())
    assert not solid["bodies"][0]["ghost"]
    assert d["views"]["close"] == [[0, 0, 0], [5, 5, 5]]


def test_plate_view_names_each_body_from_the_parts_line(tmp_path):
    scad = tmp_path / "model.scad"
    scad.write_text("// parts: front, back\n")
    stl = tmp_path / "m.stl"
    trimesh.util.concatenate([trimesh.creation.box((5, 5, 5)),
                              trimesh.creation.box((5, 5, 5)).apply_translation((0, 20, 0))]).export(stl)
    d = _data(plate_viewer(stl, scad, tmp_path / "v.html", "t").read_text())
    assert [b["name"] for b in d["bodies"]] == ["front", "back"]
    assert not any(b["ghost"] for b in d["bodies"])      # the plate view is solid: it is the print


def test_browser_url_is_the_windows_form_under_wsl(tmp_path, monkeypatch):
    f = tmp_path / "a b.html"
    monkeypatch.setenv("WSL_DISTRO_NAME", "Ubuntu")
    assert browser_url(f) == "file://wsl.localhost/Ubuntu" + str(f.resolve()).replace(" ", "%20")
    monkeypatch.delenv("WSL_DISTRO_NAME")
    assert browser_url(f) == f.resolve().as_uri()
