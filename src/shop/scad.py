"""Build an OpenSCAD model the same way export_all builds a build123d one.

Whichever OpenSCAD this box has: ``$OPENSCAD``, a native ``openscad`` on
PATH or in ``~/.local/bin``, or the macOS app. The Windows install is never
picked on its own: it is unsigned, so Smart App Control blocks it. When
``$OPENSCAD`` names a Windows exe from WSL, file arguments are converted with
``wslpath -w``; the repo is reachable from Windows as a ``\\\\wsl.localhost``
UNC path. If the exe cannot write to a UNC path the output is written to the
Windows temp dir and moved back.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import time
import zipfile
from pathlib import Path

import ezdxf

from . import slicer3mf
from .render import render_png

# Searched after $OPENSCAD and a native ``openscad`` on PATH, in this order.
CANDIDATES = (
    Path.home() / ".local/bin/openscad",  # install-openscad-linux; a session's PATH can lack this directory
    Path("/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD"),  # macOS
)
WIN_TEMP = Path("/mnt/c/Users/Solace/AppData/Local/Temp")
ISO_CAMERA = "0,0,0,55,0,25,200"  # gimbal: tx,ty,tz,rx,ry,rz,dist; dist/translate overridden by --viewall/--autocenter


def find_openscad() -> Path | None:
    env = os.environ.get("OPENSCAD")
    if env and Path(env).exists():
        return Path(env)
    native = shutil.which("openscad")
    if native:
        return Path(native)
    for c in CANDIDATES:
        if c.exists():
            return c
    return None


def _winpath(p: Path) -> str:
    return subprocess.run(["wslpath", "-w", str(p)], check=True, capture_output=True, text=True).stdout.strip()


class OpenSCAD:
    def __init__(self, exe: Path | None = None):
        self.exe = exe or find_openscad()
        if self.exe is None:
            raise FileNotFoundError(
                "openscad not found; run scripts/install-openscad-linux (Mac: scripts/install-openscad-mac)"
                " or set OPENSCAD=/path/to/openscad")
        self.windows = self.exe.suffix.lower() == ".exe"  # Windows exe driven from WSL
        self._help: str | None = None
        self.staged = False  # route files through the Windows temp dir (see run)

    def version(self) -> str:
        r = subprocess.run([str(self.exe), "--version"], capture_output=True, text=True)
        return (r.stdout + r.stderr).strip()

    def help(self) -> str:
        if self._help is None:
            r = subprocess.run([str(self.exe), "--help"], capture_output=True, text=True)
            self._help = r.stdout + r.stderr
        return self._help

    def backend_args(self) -> list[str]:
        return ["--backend=manifold"] if "--backend" in self.help() else []

    def run(self, scad: Path, out: Path, *args: str) -> subprocess.CompletedProcess:
        """Run ``openscad -o out args scad``.

        UNC paths first (2021.01 reads and writes them). The 2026 nightly cannot
        chdir to a ``\\\\wsl.localhost`` input dir and does not land output on one
        either, so on failure the project's ``*.scad`` files are staged in the
        Windows temp dir and the output moved back; once that works it is used
        for the rest of this instance's calls.
        """
        out.parent.mkdir(parents=True, exist_ok=True)
        base = [str(self.exe), *self.backend_args(), *args]
        if not self.windows:
            cmd = [base[0], "-o", str(out), *base[1:], str(scad)]
            r = subprocess.run(cmd, capture_output=True, text=True)
            if r.returncode == 0 and out.exists():
                return r
            raise RuntimeError(f"openscad failed ({r.returncode}): {' '.join(cmd)}\n{r.stdout}\n{r.stderr}")
        r = None
        if not self.staged:
            cmd = [base[0], "-o", _winpath(out), *base[1:], _winpath(scad)]
            r = subprocess.run(cmd, capture_output=True, text=True)
            if r.returncode == 0 and out.exists():
                return r
        if WIN_TEMP.is_dir():
            root = WIN_TEMP / f"shop_{os.getpid()}"
            outside = _outside_includes(scad.parent)
            depth = max((len([s for s in rel.parts if s == ".."]) for rel in outside), default=0)
            stage = root.joinpath(*["_"] * depth)  # deep enough that every ../ lands inside root
            stage.mkdir(parents=True, exist_ok=True)
            for f in (*scad.parent.glob("*.scad"), *scad.parent.glob("*.stl")):  # .stl: import() inputs
                shutil.copy(f, stage / f.name)
            for rel in outside:
                dst = Path(os.path.normpath(stage / rel))
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy(scad.parent / rel, dst)
            s_out = stage / out.name
            cmd = [base[0], "-o", _winpath(s_out), *base[1:], _winpath(stage / scad.name)]
            r = subprocess.run(cmd, capture_output=True, text=True, cwd=stage)
            if r.returncode == 0 and s_out.exists():
                shutil.move(str(s_out), str(out))
                self.staged = True
                return r
        raise RuntimeError(f"openscad failed ({r.returncode}): {' '.join(cmd)}\n{r.stdout}\n{r.stderr}")

    def cleanup(self) -> None:
        shutil.rmtree(WIN_TEMP / f"shop_{os.getpid()}", ignore_errors=True)


def _outside_includes(proj: Path) -> set[Path]:
    """``include``/``use`` targets that climb out of ``proj`` (``<../other/box.scad>``), as paths relative to it.

    One level only: a file reached this way must not itself climb further.
    """
    refs = set()
    for f in proj.glob("*.scad"):
        for m in re.findall(r"^\s*(?:include|use)\s*<(\.\./[^>]+)>", f.read_text(), re.M):
            if (proj / m).is_file():
                refs.add(Path(m))
    return refs


# Layer name -> RGB. LightBurn assigns imported DXF geometry to its layers by
# colour, not by layer name, so each name carries a LightBurn palette colour
# (00 black, 01 blue, 02 red). Names match the build123d exports ("cut").
LIGHTBURN_LAYERS = {
    "cut": (255, 0, 0),  # LightBurn 02
    "score": (0, 0, 255),  # LightBurn 01
    "engrave": (0, 0, 0),  # LightBurn 00
}


def finish_dxf(parts: dict[str, Path], out: Path) -> Path:
    """Merge raw OpenSCAD DXFs into one R2010 DXF in millimetres, one layer each.

    ``parts`` maps a LightBurn layer name to the raw DXF whose geometry goes on
    it. OpenSCAD writes no units and puts everything on layer ``0``; the output
    has ``$INSUNITS`` 4 (mm), each layer named and coloured, and every entity
    on its layer with colour BYLAYER. Lines and polylines are copied as is.
    """
    doc = ezdxf.new("R2010", units=ezdxf.units.MM)
    doc.header["$MEASUREMENT"] = 1  # metric
    msp = doc.modelspace()
    for name, src in parts.items():
        layer = doc.layers.add(name)
        layer.rgb = LIGHTBURN_LAYERS[name]
        attribs = {"layer": name}
        for e in ezdxf.readfile(src).modelspace():
            kind = e.dxftype()
            if kind == "LINE":
                msp.add_line(e.dxf.start, e.dxf.end, dxfattribs=attribs)
            elif kind == "LWPOLYLINE":
                msp.add_lwpolyline(e.get_points(), format="xyseb", close=e.closed, dxfattribs=attribs)
            else:
                raise ValueError(f"{src}: unexpected {kind} from OpenSCAD")
    out.parent.mkdir(parents=True, exist_ok=True)
    doc.saveas(out)
    return out


def has_mode_variable(scad_path: Path) -> bool:
    return re.search(r'^\s*mode\s*=\s*"', scad_path.read_text(), re.M) is not None


def has_breakaway_fins_variable(scad_path: Path) -> bool:
    """The model has breakaway fins it can leave out or draw alone: a top-level ``breakaway_fins = "on"; // [on, off, only]``."""
    return re.search(r'^\s*breakaway_fins\s*=\s*"', scad_path.read_text(), re.M) is not None


def export_apart(osc: OpenSCAD, scad_path: Path, stl: Path, *args: str) -> int:
    """Write ``stl`` as the model without its fins plus its fins alone, laid together and not unioned, so a rib that
    touches the part stays a separate body. Returns the number of bodies the two exports hold."""
    import trimesh

    halves = []
    try:
        for value in ("off", "only"):
            tmp = stl.with_name(f"{stl.stem}.fins-{value}.stl")
            osc.run(scad_path, tmp, *args, "-D", f'breakaway_fins="{value}"')
            halves.append(trimesh.load(tmp, force="mesh"))
    finally:
        for value in ("off", "only"):
            stl.with_name(f"{stl.stem}.fins-{value}.stl").unlink(missing_ok=True)
    # ASCII, as OpenSCAD wrote the halves: a binary STL's single precision merges vertices a model keeps a hair apart,
    # and the reloaded mesh is then open and in pieces
    trimesh.util.concatenate(halves).export(stl, file_type="stl_ascii")
    return sum(len(h.split(only_watertight=False)) for h in halves)


def bodies(mesh) -> list:
    """A mesh's separate bodies. A sealed cavity's surface is a shell of its own, turned inward; it stays with the
    body round it, or the slicer gets the body solid and the cavity as a loose object."""
    import trimesh

    shells = mesh.split(only_watertight=False)
    voids = [s for s in shells if s.is_watertight and s.volume < 0]
    solids = [s for s in shells if not any(s is v for v in voids)]
    held = {id(s): [s] for s in solids}
    for v in voids:
        around = [s for s in solids if (s.bounds[0] <= v.bounds[0]).all() and (s.bounds[1] >= v.bounds[1]).all()]
        if around:
            held[id(min(around, key=lambda s: s.volume))].append(v)
        else:
            solids.append(v)
            held[id(v)] = [v]
    return [trimesh.util.concatenate(held[id(s)]) if len(held[id(s)]) > 1 else s for s in solids]


def split_bodies(stl: Path) -> list:
    """The STL's separate bodies, front to back then left to right (stable names across builds)."""
    import trimesh

    parts = bodies(trimesh.load(stl, force="mesh"))
    return sorted(parts, key=lambda b: (round(b.bounds[0][1], 1), round(b.bounds[0][0], 1)))


def part_names(scad: Path) -> list[str]:
    """Names from a ``// parts: base, lid`` line, in split_bodies order (front to back, then left to right)."""
    m = re.search(r"^//\s*parts:\s*(.+)$", Path(scad).read_text(), re.M)
    return [n.strip() for n in m.group(1).split(",") if n.strip()] if m else []


def body_names(declared: list[str], n: int, base: str) -> tuple[list[str], str | None]:
    """A name per body: the ``// parts:`` names when there is one per body, else ``base`` (one body)
    or ``base-1``, ``base-2``, ... with a warning to declare them."""
    if n == 1:
        return [declared[0] if declared else base], None
    if len(declared) == n:
        return declared, None
    return [f"{base}-{i}" for i in range(1, n + 1)], (
        f"{n} objects but {len(declared)} names on the '// parts:' line;"
        f" objects are named {base}-1, {base}-2, ...: declare a name per part")


def name_object(tmf: Path, name: str) -> None:
    """Replace OpenSCAD's default object name in a one-object 3MF."""
    with zipfile.ZipFile(tmf) as z:
        items = [(i, z.read(i.filename)) for i in z.infolist()]
    with zipfile.ZipFile(tmf, "w", zipfile.ZIP_DEFLATED) as z:
        for info, data in items:
            if info.filename == "3D/3dmodel.model":
                data = data.decode().replace('name="OpenSCAD Model"', f'name="{name}"', 1).encode()
            z.writestr(info, data)


def build_scad(scad_path: Path | str, outdir: Path | str, name: str, two_d: bool = False, *, render: bool = True, threemf: bool = False) -> dict:
    """Write ``name``.stl (and .dxf when ``two_d``, .3mf when asked) plus PNGs into ``outdir``.

    The DXF is in millimetres with its geometry on the LightBurn layer ``cut``
    (see ``finish_dxf``).

    For a 2D model that exposes ``mode = "2d"`` the STL is the extruded form
    (``-D mode="3d"``). A model with a top-level ``breakaway_fins = "on"`` is exported twice, ``-D breakaway_fins="off"`` and
    ``-D breakaway_fins="only"``, and the two laid together without a union: its fins are bodies of their own in the STL
    and objects of their own in the 3MF, named on the ``// parts:`` line like any body. Returns format -> path,
    plus ``times`` (seconds) and
    ``version``; render failures are recorded under ``render_error``.
    """
    scad_path, outdir = Path(scad_path), Path(outdir)
    osc = OpenSCAD()
    paths: dict = {"version": osc.version(), "times": {}}
    t0 = time.perf_counter()
    three_d: list[str] = ["-D", 'mode="3d"'] if two_d and has_mode_variable(scad_path) else []
    if two_d:
        dxf = outdir / f"{name}.dxf"
        raw = outdir / f"{name}.raw.dxf"
        osc.run(scad_path, raw)
        finish_dxf({"cut": raw}, dxf)
        raw.unlink()
        paths["dxf"] = dxf
    apart = None  # bodies in a model exported with its fins apart
    if not two_d or three_d:
        stl = outdir / f"{name}.stl"
        if has_breakaway_fins_variable(scad_path):
            apart = export_apart(osc, scad_path, stl, *three_d)
        else:
            osc.run(scad_path, stl, *three_d)
        paths["stl"] = stl
    if threemf:
        tmf = outdir / f"{name}.3mf"
        prior = slicer3mf.read_prior(tmf)
        before = slicer3mf.read_existing(tmf)
        if apart is None:
            osc.run(scad_path, tmf, *three_d)
        paths["3mf"] = tmf
        bodies = split_bodies(paths["stl"]) if "stl" in paths else []
        declared = part_names(scad_path)
        base = name.removesuffix("_scad")
        if apart is not None or len(bodies) > 1:  # a plate: one object per body, so the slicer can move each
            from .plate import Placed, write_3mf

            declared, warning = body_names(declared, len(bodies), base)
            if apart not in (None, len(bodies)):
                warning = f"{apart} bodies exported but {len(bodies)} in the STL: a fin shares an edge with the part and reads as one body with it"
            if warning:
                paths["3mf_warning"] = warning
            write_3mf([Placed(n, b) for n, b in zip(declared, bodies)], tmf)
            if prior is not None:
                paths["3mf_note"] = slicer3mf.archive(prior, tmf) + "; settings not carried onto a multi-object plate"
        else:
            name_object(tmf, declared[0] if declared else base)
            if prior is not None:
                paths["3mf_note"] = slicer3mf.carry(prior, tmf)
        slicer3mf.keep_if_unchanged(before, tmf)
    paths["times"]["export"] = time.perf_counter() - t0

    if render:
        t1 = time.perf_counter()
        png = outdir / f"{name}.png"
        try:
            osc.run(
                scad_path, png, *three_d,
                "--render", "--autocenter", "--viewall", "--imgsize=1200,900",
                "--colorscheme=Tomorrow", f"--camera={ISO_CAMERA}",
            )
            paths["png"] = png
        except RuntimeError as e:
            paths["render_error"] = str(e)
        paths["times"]["render_openscad"] = time.perf_counter() - t1
        if "stl" in paths:
            t2 = time.perf_counter()
            try:
                pngs = render_png(paths["stl"], outdir / f"{name}_pv.png")
                paths["png_pv"] = pngs[0]
                if len(pngs) > 1:
                    paths["png_views"] = pngs[1]
            except Exception as e:  # noqa: BLE001
                paths["render_error"] = f"{type(e).__name__}: {e}"
            paths["times"]["render_pyvista"] = time.perf_counter() - t2
    osc.cleanup()
    return paths
