"""What pull takes a screw or a heat-set insert out of a printed hole, and does its boss come off first?

    shop pull <diameter> <engagement> [ASA|ASA-CF|ABS] [--hole D] [--boss D] [--flat] [--insert]

A screw's thread, cut or printed, is given as a range between two moulders' readings of the area that shears. An
insert's range runs from the least share of the relation a maker's insert held to the whole of it. The hole's lean from
print Z picks the strength: a pull along Z shears the thread through the layers and pulls a boss's layers apart; a pull
along the layers does the reverse.

Pencil, as ``shop.strength``: a finding to read and to try in a vise. It never fails a build.
"""

from __future__ import annotations

import math
import sys
from dataclasses import dataclass, field

from .formulas import screw
from .formulas.materials import Value, material
from .strength import G, PROFILES, Profile, _angled

INSERT_WALLS = 2.4   # mm of walls round an insert's hole, past which it held no more: Kastner et al., J. Manuf. Mater.
#                      Process. 7(1) 42, 2023, sec. 3.2, https://www.mdpi.com/2504-4494/7/1/42


@dataclass
class PullReport:
    name: str
    what: str                    # "thread" | "insert"
    material: str
    profile: Profile
    angle: float                 # degrees between the hole and print Z
    grip: tuple[float, float]    # N: the thread or the insert lets go somewhere between these
    boss: Value | None           # N: the boss parts from its floor
    first: str                   # what lets go first: "thread" | "insert" | "boss" | "either"
    notes: list[str] = field(default_factory=list)


def check_pull(name: str, diameter: float, engagement: float, material_name: str = "ASA", *, insert: bool = False,
               hole: float | None = None, pitch_diameter: float | None = None, boss: float | None = None,
               angle: float = 0.0, profile: str | Profile | None = None) -> PullReport:
    """The pull that frees a screw, or an insert, from a printed hole.

    ``diameter``   the screw's outside, or the insert's over its knurls. ``engagement`` the length of thread or knurl
                   in the plastic; in a boss, only what lies above its foot loads the foot.
    ``hole``       the hole as drawn. A screw's pitch diameter, if not given, is taken as the hole's: the size the guide
                   asks for (formulas/screw.py, DUPONT p. 67).
    ``boss``       the outside of the round boss it stands in, None in a thick part.
    ``angle``      degrees between the hole and print Z.
    ``profile``    the print profile; if not given, the material's own, or "asa" where it has none.
    """
    if min(diameter, engagement) <= 0:
        raise ValueError(f"{name}: the diameter and the engagement must be more than 0")
    if boss is not None and hole is None:
        raise ValueError(f"{name}: a boss needs its hole's size")
    if boss is not None and boss <= max(hole, diameter):
        raise ValueError(f"{name}: a {boss:g} boss leaves no plastic round a {max(hole, diameter):g} hole")
    m = material(material_name)
    if profile is None:
        own = material_name.lower()
        profile = own if (PROFILES / f"{own}.json").exists() else "asa"
    prof = Profile.load(profile) if isinstance(profile, str) else profile
    shears = _angled(m, "tensile_strength", 90 - angle)   # square to the pull, so the other direction's strength
    if insert:
        grip = (screw.INSERT_SHARE * screw.insert_pull_out(diameter, engagement, shears.low),
                screw.insert_pull_out(diameter, engagement, shears.high))
    else:
        dp = pitch_diameter or hole or diameter
        grip = (screw.strip_out_force_half(diameter, engagement, shears.low / math.sqrt(3)),
                screw.strip_out_force(dp, engagement, shears.high))
        grip = (min(grip), max(grip))
    what = "insert" if insert else "thread"
    r = PullReport(name, what, material_name, prof, angle, grip, None, what)
    if boss is not None:
        parts = _angled(m, "tensile_strength", angle)
        core = max(0.0, boss - 2 * prof.wall) ** 2 - (hole + 2 * prof.wall) ** 2   # infill, where the walls do not meet
        solid = 1 - (1 - prof.infill) * max(0.0, core) / (boss**2 - hole**2)
        r.boss = Value(*(solid * screw.boss_tear_off(boss, hole, s) for s in parts[:3]), "N", "pencil", parts.source)
        r.first = "boss" if r.boss.high < grip[0] else what if r.boss.low > grip[1] else "either"
        r.notes.append("a straight pull only: a screw being driven also twists its boss, and one that bottoms in a "
                       "blind hole jacks it up")
    if insert and prof.wall < INSERT_WALLS:
        r.notes.append(f"{prof.wall:.1f} mm of walls round the hole: under {INSERT_WALLS} an insert has let go sooner")
    r.notes.append("a brief pull: less if left loaded (creep is not in this)")
    return r


def text(r: PullReport) -> str:
    lo, hi = r.grip
    way = ("up through the layers" if r.angle <= 15 else "along the layers" if r.angle >= 75 else
           f"{r.angle:.0f}° off print Z")
    says = {"thread": "the thread strips; the boss stays", "insert": "the insert pulls out; the boss stays",
            "boss": "the boss comes off its floor", "either": f"either: the boss's range and the {r.what}'s overlap"}
    least, most = (lo, hi) if r.boss is None else (min(lo, r.boss.low), min(hi, r.boss.high))
    out = [f"pull-out: {r.name} · {r.material} (pencil: makers' data sheets) · {r.profile.name} profile · hole {way}",
           f"  {'thread strips' if r.what == 'thread' else 'insert pulls out':<20} {lo:.0f} to {hi:.0f} N"]
    if r.boss:
        out += [f"  boss tears off       {r.boss.value:.0f} N ({r.boss.low:.0f} to {r.boss.high:.0f})",
                f"  lets go first        {says[r.first]}"]
    out += [f"  try it: clamp the part, pull straight on the screw; predicted to let go between {least / G:.0f} and "
            f"{most / G:.0f} kg"]
    return "\n".join(out + [f"  note: {n}" for n in r.notes])


def main(argv: list[str]) -> int:
    opts, args = {}, list(argv)
    try:
        for flag in ("--hole", "--boss"):
            if flag in args:
                i = args.index(flag)
                if i + 1 == len(args):
                    raise ValueError(f"{flag} needs a size in mm")
                opts[flag[2:]] = float(args[i + 1])
                del args[i:i + 2]
        for flag in ("--flat", "--insert"):
            if flag in args:
                args.remove(flag)
                opts[flag[2:]] = True
        if not 2 <= len(args) <= 3:
            raise ValueError("a diameter and an engagement, in mm")
        size, deep = float(args[0]), float(args[1])
        kind = "insert" if opts.get("insert") else "screw"
        r = check_pull(f"{size:g} {kind}, {deep:g} deep", size, deep, args[2].upper() if len(args) > 2 else "ASA",
                       insert="insert" in opts, hole=opts.get("hole"), boss=opts.get("boss"),
                       angle=90.0 if "flat" in opts else 0.0)
    except (ValueError, KeyError) as e:
        print(f"{e.args[0]}\nusage: shop pull <diameter> <engagement> [ASA|ASA-CF|ABS] [--hole D] [--boss D] [--flat] "
              "[--insert]\n  diameter: a screw's outside, an insert's over its knurls; --flat: the hole lies along the layers")
        return 2
    print(text(r))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
