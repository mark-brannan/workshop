"""The slice guard: a part over the tip ratio is refused unless a full brim grips its whole outline, or the user says so.

The case it was written for: k2-nozzle-wiper's bare mount (a4cf20d, 2026-12-07), 20 mm tall on a 6.5 mm mean foot,
in a modelled ring round its shadow's hull that touched it at a few corners; it failed into spaghetti.
"""

import json
import zipfile

import shapely
import trimesh
from shapely.geometry import box
from shapely.ops import unary_union

from shop import footing, orcaslice, threemf

L = unary_union([box(0, 0, 30, 3), box(0, 0, 3, 30)])   # an L foot, 3 wide arms: mean foot 5.7
HEIGHT = 20                                               # ratio 3.5: tips


def solid(poly, height):
    """A polygon (holes allowed) extruded from the bed; constrained Delaunay caps, so no triangulation engine needed."""
    caps = [list(t.exterior.coords)[:3] for t in shapely.constrained_delaunay_triangles(poly).geoms]
    tris = [[(*p, 0) for p in t] for t in caps] + [[(*p, height) for p in reversed(t)] for t in caps]
    for r in (poly.exterior, *poly.interiors):
        c = list(r.coords)
        for (x0, y0), (x1, y1) in zip(c, c[1:]):
            tris += [[(x0, y0, 0), (x1, y1, 0), (x1, y1, height)], [(x0, y0, 0), (x1, y1, height), (x0, y0, height)]]
    m = trimesh.Trimesh(**trimesh.triangles.to_kwargs(tris))
    m.merge_vertices()
    return m


def ring(inner, gap=0.1, width=6.0):
    return solid(inner.buffer(width, join_style=2).difference(inner.buffer(gap, join_style=2)), 0.4)


def plate(path, parts, settings=None, overrides=None):
    """A 3MF of named meshes, each one object in bed coordinates, as an Orca export lays them out."""
    objs, items, cfg = [], [], []
    for i, (name, m) in enumerate(parts, 1):
        v = "".join(f'<vertex x="{x}" y="{y}" z="{z}"/>' for x, y, z in m.vertices)
        t = "".join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in m.faces)
        objs.append(f'<object id="{i}" type="model"><mesh><vertices>{v}</vertices><triangles>{t}</triangles></mesh></object>')
        items.append(f'<item objectid="{i}" transform="1 0 0 0 1 0 0 0 1 100 100 0"/>')
        extra = "".join(f'<metadata key="{k}" value="{v}"/>' for k, v in (overrides or {}).get(name, {}).items())
        cfg.append(f'<object id="{i}"><metadata key="name" value="{name}"/>{extra}</object>')
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("3D/3dmodel.model", '<?xml version="1.0"?><model unit="millimeter" '
                   'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">'
                   f'<resources>{"".join(objs)}</resources><build>{"".join(items)}</build></model>')
        z.writestr("Metadata/model_settings.config", f'<?xml version="1.0"?><config>{"".join(cfg)}</config>')
        z.writestr("Metadata/project_settings.config", json.dumps({"brim_type": "no_brim", "brim_width": "5", **(settings or {})}))
    return path


def test_the_l_tips():
    assert footing.tips(L, HEIGHT)


def test_reader_names_and_places_each_object(tmp_path):
    objs = threemf.objects(plate(tmp_path / "p.3mf", [("mount", solid(L, HEIGHT))], overrides={"mount": {"brim_type": "outer_only"}}))
    assert [o.name for o in objs] == ["mount"]
    assert objs[0].mesh.bounds[0].tolist() == [100, 100, 0]
    assert objs[0].settings == {"brim_type": "outer_only"}


def test_tall_part_with_no_brim_is_refused(tmp_path):
    (r,) = footing.refusals(plate(tmp_path / "p.3mf", [("mount", solid(L, HEIGHT))]))
    assert r.startswith("mount: 20.0 mm tall on a 5.7 mm mean foot, ratio 3.5")


def test_short_part_with_no_brim_passes(tmp_path):
    assert footing.refusals(plate(tmp_path / "p.3mf", [("mount", solid(L, 10))])) == []


def test_orca_outer_brim_passes(tmp_path):
    assert footing.refusals(plate(tmp_path / "p.3mf", [("mount", solid(L, HEIGHT))], {"brim_type": "outer_only"})) == []


def test_orca_outer_brim_on_the_object_alone_passes(tmp_path):
    p = plate(tmp_path / "p.3mf", [("mount", solid(L, HEIGHT))], overrides={"mount": {"brim_type": "outer_and_inner"}})
    assert footing.refusals(p) == []


def test_brim_ears_or_a_narrow_brim_are_refused(tmp_path):
    assert footing.refusals(plate(tmp_path / "a.3mf", [("mount", solid(L, HEIGHT))], {"brim_type": "brim_ears"}))
    assert footing.refusals(plate(tmp_path / "b.3mf", [("mount", solid(L, HEIGHT))], {"brim_type": "outer_only", "brim_width": "3"}))


def test_modelled_ring_round_the_hull_is_refused(tmp_path):
    """Today's failure: a ring 0.1 off the hull of the shadow grips the outer edges and leaves the crotch bare."""
    p = plate(tmp_path / "p.3mf", [("mount", solid(L, HEIGHT)), ("mount-brim", ring(L.convex_hull))])
    (r,) = footing.refusals(p)
    assert "modelled brim grips 56%" in r


def test_modelled_brim_hugging_the_outline_passes(tmp_path):
    p = plate(tmp_path / "p.3mf", [("mount", solid(L, HEIGHT)), ("mount-brim", ring(L))])
    assert footing.refusals(p) == []


def test_override_passes_and_echoes_the_users_words(tmp_path, capsys):
    kept = plate(tmp_path / "p.3mf", [("mount", solid(L, HEIGHT))])
    gcode = tmp_path / "p.gcode"
    gcode.write_text("; g-code\n")
    assert orcaslice.tip_guard(kept, gcode, "print it bare, I'll watch it (owner, 2026-12-07)") is False
    assert "overridden by the user: print it bare, I'll watch it (owner, 2026-12-07)" in capsys.readouterr().out
    assert gcode.exists()


def test_refusal_deletes_the_gcode(tmp_path, capsys):
    kept = plate(tmp_path / "p.3mf", [("mount", solid(L, HEIGHT))])
    gcode = tmp_path / "p.gcode"
    gcode.write_text("; g-code\n")
    assert orcaslice.tip_guard(kept, gcode, None) is True
    assert not gcode.exists()
    assert "refused" in capsys.readouterr().err
