"""``shop gauge``: a thin fit-check print of a plate-like model, with no modelling.

    shop gauge projects/<slug> "mount()" <z_plate> [<z_wall>]

Writes ``part-gauge.scad`` beside ``model.scad`` and builds the project. The gauge is
two horizontal slices of the finished part, re-extruded thin: one through the plate
at ``z_plate`` (outline and through-holes), one through the walls at ``z_wall`` (what
the mating object sits against; leave it out for a bare plate). It follows the model,
so a moved hole moves in the gauge on the next build. The model's top-level ``$fn``,
``$fa`` and ``$fs``, where set to a number, are copied into it, since ``use`` drops them and the slices would
come out with OpenSCAD's coarse default facets.

It keeps every feature the slices cross and misses any they do not (a countersink, a
blind hole). A gauge that should drop features or save plastic is written by hand
instead; this command never overwrites a ``part-gauge.scad`` it did not generate.
The generated file is self-contained, so it builds wherever ``model.scad`` does.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

MARK = "// Fit-check gauge, generated:"

TEMPLATE = """{mark} shop gauge projects/{slug} "{call}" {args}
// Two horizontal slices of the finished part, re-extruded thin. Rerun the command to change it;
// a hand-written gauge replaces this file and drops this first line.
// parts: {slug}-gauge
use <model.scad>
{facets}
/* [Gauge] */
z_plate = {z_plate};   // slice height through the plate: its outline and through-holes
z_wall = {z_wall};    // slice height through the walls the object sits against; below 0 for none
gauge_t = {t};       // gauge plate thickness
gauge_rise = {rise};    // gauge wall height above the plate

module gauge_slice() {{
    linear_extrude(gauge_t) projection(cut = true) translate([0, 0, -z_plate]) children();
    if (z_wall >= 0) translate([0, 0, gauge_t - 0.01]) linear_extrude(gauge_rise + 0.01) projection(cut = true) translate([0, 0, -z_wall]) children();
}}

gauge_slice() {call};
"""


def _num(x: float) -> str:
    return f"{x:g}"


def _facets(model: str) -> str:
    """The model's top-level facet settings, one line each, as literal numbers.

    One set by anything else (a variable, an expression) is named on stderr, not copied."""
    code = re.sub(r"/\*.*?\*/|//[^\n]*", "", model, flags=re.S)
    code = re.sub(r"\b(?:include|use)\s*<[^>]*>", ";", code)
    top, depth = [], 0
    for ch in code:  # keep what is outside every {} block; a closed block ends its statement
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            top.append(";")
        elif depth == 0:
            top.append(ch)
    out = ""
    for statement in "".join(top).split(";"):
        m = re.fullmatch(r"\s*(\$f[nas])\s*=(?!=)(.+?)\s*", statement, re.S)
        if not m:
            continue
        k, v = m[1], m[2].strip()
        if re.fullmatch(r"[\d.]+", v):
            out += f"{k} = {v};\n"
        else:
            print(f"shop gauge: model.scad sets {k} = {v}, not copied; set it in part-gauge.scad by hand",
                  file=sys.stderr)
    return out


def write_gauge(proj: Path, call: str, z_plate: float, z_wall: float | None = None, t: float = 1, rise: float = 2) -> Path:
    """Write ``proj/part-gauge.scad`` slicing ``call`` (a module of ``model.scad``) and return its path."""
    model = proj / "model.scad"
    if not model.exists():
        raise FileNotFoundError(f"{proj}: no model.scad to slice")
    call = call.strip().rstrip(";")
    if not call.endswith(")"):
        call += "()"
    out = proj / "part-gauge.scad"
    if out.exists() and not out.read_text().startswith(MARK):
        raise FileExistsError(f"{out} is hand-written; remove it first to generate one")
    args = _num(z_plate) + ("" if z_wall is None else f" {_num(z_wall)}")
    out.write_text(TEMPLATE.format(
        mark=MARK, slug=proj.name, call=call, args=args, facets=_facets(model.read_text()),
        z_plate=_num(z_plate), z_wall=_num(-1 if z_wall is None else z_wall), t=_num(t), rise=_num(rise),
    ))
    return out


def main(argv: list[str]) -> int:
    if len(argv) not in (3, 4):
        print(__doc__.strip())
        return 2
    from . import build

    proj = Path(argv[0]).resolve()
    try:
        out = write_gauge(proj, argv[1], float(argv[2]), float(argv[3]) if len(argv) == 4 else None)
    except (OSError, ValueError) as e:
        print(f"shop gauge: {e}", file=sys.stderr)
        return 1
    print(f"wrote {out}")
    return build.build_project(proj)
