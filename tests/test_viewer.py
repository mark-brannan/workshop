import base64
import json
import re
from pathlib import Path

import numpy as np
import trimesh

from shop.viewer import Body, Scene, browser_url, plate_viewer, write_viewer


def _data(html: str) -> dict:
    return json.loads(re.search(r"const D = (\{.*?\});\n", html).group(1))


def test_meshes_round_trip_through_the_page(tmp_path):
    box, ball = trimesh.creation.box((10, 20, 30)), trimesh.creation.icosphere()
    out = write_viewer(tmp_path / "v.html", "t", [Body("box", box), Body("ball", ball, "#123456", ghost=True)],
                       views={"close": ((0, 0, 0), (5, 5, 5))})
    d = _data(out.read_text())
    (S,) = d["scenes"]
    m = d["meshes"][S["bodies"][0]["mesh"]]
    v = np.frombuffer(base64.b64decode(m["v"]), "<f4").reshape(-1, 3)
    f = np.frombuffer(base64.b64decode(m["f"]), "<u4").reshape(-1, 3)
    assert np.allclose(v, box.vertices) and (f == box.faces).all()
    assert S["bodies"][1]["ghost"] and S["bodies"][1]["color"] == "#123456"
    assert S["bodies"][0]["ghost"]          # every part opens see-through by default
    solid = _data(write_viewer(tmp_path / "s.html", "t", [Body("box", box, ghost=False)]).read_text())
    assert not solid["scenes"][0]["bodies"][0]["ghost"]
    assert S["views"]["close"] == [[0, 0, 0], [5, 5, 5]]
    assert "__" not in out.read_text()


def test_alternatives_are_tabs_each_with_its_own_views_and_a_shared_stand_in_stored_once(tmp_path):
    panel = Body("panel", trimesh.creation.box((100, 2, 100)), "#7d858f")
    a = Body("deep", trimesh.creation.box((10, 56, 10)))
    b = Body("thin", trimesh.creation.box((10, 29, 10)))
    d = _data(write_viewer(tmp_path / "v.html", "t", scenes=[
        Scene("56", [a, panel], views={"near": ((0, 0, 0), (1, 1, 1))}), Scene("29", [b, panel], note="drawn beside")]).read_text())
    assert [S["name"] for S in d["scenes"]] == ["56", "29"]
    assert len(d["meshes"]) == 3
    assert d["scenes"][0]["bodies"][1]["mesh"] == d["scenes"][1]["bodies"][1]["mesh"]
    assert "near" in d["scenes"][0]["views"] and not d["scenes"][1]["views"]


def test_a_body_with_a_joint_carries_its_range_and_opens_see_through_like_any_other(tmp_path):
    from shop.travel import Hinge, Slide

    box = trimesh.creation.box((10, 10, 10))
    d = _data(write_viewer(tmp_path / "v.html", "t", [
        Body("flap", box, joint=Hinge((1, 2, 3), (0, 1, 0), 0, 95)), Body("drawer", box, joint=Slide((1, 0, 0), 0, 30)), Body("wall", box)]).read_text())
    flap, drawer, wall = d["scenes"][0]["bodies"]
    assert flap["joint"] == {"name": "hinge", "unit": "°", "lo": 0, "hi": 95, "turns": True, "along": [0, 1, 0], "point": [1, 2, 3]}
    assert drawer["joint"]["along"] == [1, 0, 0] and not drawer["joint"]["turns"] and drawer["joint"]["hi"] == 30
    assert "joint" not in wall and flap["ghost"] and drawer["ghost"]


def test_plate_view_names_each_body_from_the_parts_line(tmp_path):
    scad = tmp_path / "model.scad"
    scad.write_text("// parts: front, back\n")
    stl = tmp_path / "m.stl"
    trimesh.util.concatenate([trimesh.creation.box((5, 5, 5)),
                              trimesh.creation.box((5, 5, 5)).apply_translation((0, 20, 0))]).export(stl)
    d = _data(plate_viewer(stl, scad, tmp_path / "v.html", "t").read_text())
    bodies = d["scenes"][0]["bodies"]
    assert [b["name"] for b in bodies] == ["front", "back"]
    assert all(b["ghost"] for b in bodies)          # the plate view opens see-through too


def test_browser_url_is_the_windows_form_under_wsl(tmp_path, monkeypatch):
    f = tmp_path / "a b.html"
    monkeypatch.setenv("WSL_DISTRO_NAME", "Ubuntu")
    assert browser_url(f) == "file://wsl.localhost/Ubuntu" + str(f.resolve()).replace(" ", "%20")
    monkeypatch.delenv("WSL_DISTRO_NAME")
    assert browser_url(f) == f.resolve().as_uri()


def test_no_part_opens_opaque_unless_the_owner_asked_for_it():
    """Every part in a 3D view opens see-through (AGENTS.md, "Showing a design"). A part opens opaque only on the
    owner's word for that part, marked on its line: ``ghost=False  # opaque: owner, 2026-12-09``."""
    root = Path(__file__).resolve().parents[1]
    opaque, asked = re.compile(r"\bghost\s*=\s*False\b"), re.compile(r"#\s*opaque: owner, \d{4}-\d\d-\d\d")
    found = [f"{f.relative_to(root)}:{n}" for f in [*sorted(root.glob("projects/*/*.py")), *sorted(root.glob("src/shop/*.py"))]
             for n, line in enumerate(f.read_text().splitlines(), 1) if opaque.search(line) and not asked.search(line)]
    assert not found, f"opens opaque without the owner's word: {found}"


def test_hiding_the_panel_hides_the_tabs_too(tmp_path):
    """The fold hides the panel's #body; on both pages the tabs, bodies and views live inside it, and the fold button
    and drag handle live outside it, so a page with many tabs folds down to one button."""
    from html.parser import HTMLParser

    class Ids(HTMLParser):
        def __init__(self):
            super().__init__(); self.stack, self.under = [], {}
        def handle_starttag(self, tag, attrs):
            i = dict(attrs).get("id")
            if i: self.under[i] = [*(s for s in self.stack if s)]
            if tag not in ("input", "br", "meta"): self.stack.append(i)
        def handle_endtag(self, tag):
            if tag not in ("input", "br", "meta") and self.stack: self.stack.pop()

    widget = (Path(__file__).resolve().parents[1] / "src/shop/widget.html").read_text()
    page = write_viewer(tmp_path / "v.html", "t", scenes=[Scene(f"s{i}", [Body("box", trimesh.creation.box())])
                                                          for i in range(10)]).read_text()
    for html in (page, widget):
        p = Ids(); p.feed(html)
        for inside in ("tabs", "bodies", "views", "note"):
            assert "body" in p.under[inside], inside
        for outside in ("hd", "tog"):
            assert "body" not in p.under[outside], outside
        assert "hd" in p.under["tog"]
    js = (Path(__file__).resolve().parents[1] / "src/shop/viewer.js").read_text()
    assert re.search(r"tog\.onclick\s*=\s*fold", js) and re.search(r"e\.key === 'h'.*fold\(\)", js)
