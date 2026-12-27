"""The published formulas against their sources' own examples, held as data in src/shop/formulas/data/fixtures/."""

import ast
import importlib
import inspect
import json
import math
import sys

import pytest

from shop.formulas import hinge, layers, screw, section, snap
from shop.formulas.materials import DATA, UNVERIFIED, material, names

FILES = sorted((DATA / "fixtures").glob("*.json"))
RECORDS = [(f.stem, r) for f in FILES for r in json.loads(f.read_text())["fixtures"]]


@pytest.mark.parametrize("record", [r for _, r in RECORDS], ids=[f"{r['formula']}-{r['where'][:24]}" for _, r in RECORDS])
def test_a_formula_gives_its_sources_number(record):
    mod, fn = record["formula"].split(".")
    got = getattr(importlib.import_module(f"shop.formulas.{mod}"), fn)(**record["inputs"])
    want = record["expected"]
    got, want = (list(got), want) if isinstance(want, list) else ([got], [want])
    assert got == pytest.approx(want, abs=record["tolerance"])


def test_every_public_formula_has_a_fixture_and_says_where_it_comes_from():
    fixed = {r["formula"] for _, r in RECORDS}
    derived = {"snap.cleat_pull", "snap.locking_friction"}   # the tests below hold these two to axial_force
    for mod in (snap, section, screw, layers, hinge):
        for name, fn in inspect.getmembers(mod, inspect.isfunction):
            if name.startswith("_") or fn.__module__ != mod.__name__:
                continue
            key = f"{mod.__name__.rsplit('.', 1)[1]}.{name}"
            assert key in fixed | derived, key
            assert "Source:" in fn.__doc__, key


def test_a_cleat_is_a_snap_whose_return_face_is_its_flank():
    assert snap.cleat_pull(10, 45, 0.3) == snap.axial_force(10, 45, 0.3) == pytest.approx(10 * 1.3 / 0.7)
    lock = snap.locking_friction(60)
    assert math.isinf(snap.axial_force(10, 60, lock + 0.001)) and math.isfinite(snap.axial_force(10, 60, lock - 0.001))
    assert math.isinf(snap.axial_force(10, 90, 0))


def test_every_material_value_is_sourced_in_pencil_and_inside_its_range():
    table = json.loads((DATA / "materials.json").read_text())
    urls = {p["url"] for p in table["provenance"]}
    keys = {name: set(material(name)) for name in names()}
    assert names() == ["ASA", "ASA-CF", "ABS"] and len({frozenset(k) for k in keys.values()}) == 1
    for name in names():
        for key, v in material(name).items():
            assert v.low <= v.value <= v.high, (name, key)
            assert v.confidence == "pencil" and v.source and set(v.source) <= urls | {UNVERIFIED}, (name, key)
    for f in FILES:
        d = json.loads(f.read_text())
        assert {r["source"] for r in d["fixtures"]} <= {p["url"] for p in d["provenance"]}


def test_the_package_lifts_out_whole():
    """Nothing from the rest of shop, nothing outside the standard library."""
    for f in DATA.parent.glob("*.py"):
        for node in ast.walk(ast.parse(f.read_text())):
            if isinstance(node, ast.Import):
                assert all(a.name.split(".")[0] in sys.stdlib_module_names for a in node.names), f.name
            elif isinstance(node, ast.ImportFrom):
                assert node.level == 1 or (node.level == 0 and node.module.split(".")[0] in sys.stdlib_module_names), f.name
