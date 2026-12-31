"""Dimensioned side view of the inlet bracket, cut through the bracket and through the box, with the inlet and the
module spaces drawn in. Run after `shop build`: uv run python projects/din-rail-bench-stand/side_view.py"""

import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import trimesh
from shapely.geometry import Polygon
from shapely.ops import unary_union

HERE = Path(__file__).parent
P = {k: float(v) for k, v in re.findall(r"^(\w+)\s*=\s*([-\d.]+)\s*;", (HERE / "model.scad").read_text(), re.M)}
P["box_h"], P["box_y1"] = P["inlet_l"] + 2 * P["inlet_z"], P["box_y0"] + P["inlet_flange_w"]   # as model.scad
BG, FG, PART, BOX, PENCIL, MOD = "#1e1e1e", "#e8e8e8", "#5f86b8", "#8fd0e8", "#ffcc55", "#d98c6c"


def section(mesh, ax, axes, color, origin, normal):
    """Fill the mesh's cut, its holes left open."""
    shape = Polygon()
    for loop in sorted((Polygon(c[:, axes]) for c in mesh.section(plane_origin=origin, plane_normal=normal).discrete), key=lambda q: -q.area):
        shape = shape.symmetric_difference(loop)      # a loop inside another is a hole, one inside that is solid
    for g in getattr(unary_union(shape), "geoms", [shape]):
        ax.fill(*g.exterior.xy, color=color, lw=0)
        for hole in g.interiors:
            ax.fill(*hole.xy, color=BG, lw=0)


def dim(ax, a, b, text, off=(0, 0), color=FG, rotation=0):
    ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="<->", color=color, lw=1, shrinkA=0, shrinkB=0))
    ax.text((a[0] + b[0]) / 2 + off[0], (a[1] + b[1]) / 2 + off[1], text, color=color, fontsize=10, rotation=rotation, ha="center", va="center")


def dashed(ax, x, y, w, h, color=PENCIL, ls="--"):
    ax.add_patch(plt.Rectangle((x, y), w, h, fc="none", ec=color, lw=1.4, ls=ls, zorder=5))


def main():
    mesh = max(trimesh.load(HERE / "out" / "din-rail-bench-stand_inlet.stl").split(only_watertight=False), key=lambda m: m.volume)
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(17, 10), facecolor=BG, gridspec_kw={"width_ratios": [2.1, 1]})
    section(mesh, ax, [0, 1], PART, [0, 0, 10.2], [0, 0, 1])
    yc = (P["box_y0"] + P["box_y1"]) / 2
    box = mesh.slice_plane([0, 0, P["bracket_t"] + 1], [0, 0, 1], cap=False)
    for c in box.section(plane_origin=[0, 0, 45], plane_normal=[0, 0, 1]).discrete:
        ax.plot(c[:, 0], c[:, 1], color=BOX, lw=2)
    dashed(ax, -3, yc - P["inlet_flange_w"] / 2, 3, P["inlet_flange_w"])
    dashed(ax, 0, yc - P["inlet_w"] / 2, P["inlet_body_d"], P["inlet_w"])
    dashed(ax, P["inlet_body_d"], yc - 8.5, P["inlet_tab_d"], 17)
    ax.add_patch(plt.Circle((P["gland_x"], P["gland_y"]), P["gland_d"] / 2, fc="none", ec=PENCIL, lw=1.4, ls="--"))
    for x, d in [(P["back_x"], P["back_mod_d"]), (P["flat_x"], P["mod_d"])]:
        dashed(ax, x - P["mod_h"] / 2, P["bar_w"] + 7.5, P["mod_h"], d - 7.5, MOD, ":")
    foot, top = mesh.bounds[1][:2]
    dim(ax, (-30, 0), (-30, top), f"{top:.0f}", (-3, 0), rotation=90)
    dim(ax, (0, -8), (foot, -8), f"{foot:.0f} deep, as before", (0, -4))
    dim(ax, (0, 82), (P["box_x2"], 82), f"box {P['box_x2']:.0f}", (-18, 4))
    dim(ax, (-18, P["box_y0"]), (-18, P["box_y1"]), f"{P['box_y1'] - P['box_y0']:.0f}", (-3, 0), rotation=90)
    dim(ax, (-18, 0), (-18, P["box_y0"]), f"{P['box_y0']:.0f}", (-3, 0), rotation=90)
    ax.text(15, yc, "inlet", color=PENCIL, ha="center", va="center", fontsize=11)
    ax.text(P["gland_x"], P["gland_y"], f"cord\nhole\n{P['gland_d']:g}", color=PENCIL, ha="center", va="center", fontsize=9)
    ax.text(-28, 105, "back of\nthe desk", color=FG, fontsize=10)
    ax.text(160, 150, "dark blue: the bracket, 20 thick\nlight blue: the box's walls above it, 55\n"
            "yellow dashes: pencil, not measured\norange dots: modules on the flat rails", color=FG, fontsize=10, ha="right")
    ax.set_xlim(-40, 162)
    ax.set_title("From the side, front of the desk to the right", color=FG)

    # the post from behind; the stand's outer end, and the box's open side, on the right
    z0, zl, w = P["inlet_z"], P["inlet_l"], P["inlet_w"]
    section(mesh, bx, [2, 1], PART, [1.5, 0, 0], [1, 0, 0])
    mid = z0 + zl / 2
    dashed(bx, mid - P["inlet_flange_l"] / 2, yc - w / 2 - 2, P["inlet_flange_l"], w + 4)
    for s in (-1, 1):
        bx.plot(mid, yc + s * P["inlet_screws"] / 2, "+", color=PENCIL, ms=12)
    dim(bx, (z0, yc), (z0 + zl, yc), f"cutout {zl:g}", (0, 4), PENCIL)
    dim(bx, (mid + 17, yc - w / 2), (mid + 17, yc + w / 2), f"{w:g}", (3, -6), PENCIL, 90)
    dim(bx, (62, yc - P["inlet_screws"] / 2), (62, yc + P["inlet_screws"] / 2), f"screws {P['inlet_screws']:g}", (4, 0), PENCIL, 90)
    dim(bx, (0, 82), (P["box_h"], 82), f"{P['box_h']:g} along the rail, + {P['lid_t']:g} lid", (4, 4))
    dim(bx, (0, -8), (P["bracket_t"], -8), f"{P['bracket_t']:g}", (0, -4))
    bx.set_xlim(-12, 72)
    bx.set_title("The back post from behind, lid off\n(the lid closes the open right side)", color=FG)
    for a in (ax, bx):
        a.set_ylim(-20, 190)
        a.set_facecolor(BG)
        a.set_aspect("equal")
        a.tick_params(colors="#888888")
        a.grid(color="#2c2c2c", lw=0.5)
        a.set_axisbelow(True)
        for sp in a.spines.values():
            sp.set_color("#555555")
    out = HERE / "out" / "din-rail-bench-stand_side.png"
    fig.savefig(out, dpi=100, facecolor=BG, bbox_inches="tight")
    print(out)


if __name__ == "__main__":
    main()
