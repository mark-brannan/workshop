"""Fab outputs for a KiCad board: rule check, Gerbers, drill file, upload zip, top and bottom pictures.
For a schematic: electrical rule check, net list and picture.

Runs kicad-cli from the box's own install, else from the kicad/kicad container; a box with neither skips.
The rule check uses OSH Park's 2-layer limits (docs.oshpark.com/design-tools/kicad/kicad-design-rules).
"""

from __future__ import annotations

import csv
import json
import os
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

IMAGE = "kicad/kicad:9.0"
LAYERS = "F.Cu,B.Cu,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts"

OSHPARK_RULES = """(version 1)
(rule "oshpark clearance" (constraint clearance (min 0.1524mm)))
(rule "oshpark track width" (constraint track_width (min 0.1524mm)))
(rule "oshpark annular ring" (constraint annular_width (min 0.127mm)))
(rule "oshpark drill" (constraint hole_size (min 0.254mm)))
(rule "oshpark copper to hole" (constraint hole_clearance (min 0.127mm)))
(rule "oshpark hole to hole" (constraint hole_to_hole (min 0.127mm)))
(rule "oshpark edge keepout" (constraint edge_clearance (min 0.381mm)))
"""


def _runner(workdir: Path) -> list[str] | None:
    if shutil.which("kicad-cli"):
        return ["kicad-cli"]
    if shutil.which("docker") and subprocess.run(
            ["docker", "image", "inspect", IMAGE], capture_output=True).returncode == 0:
        return ["docker", "run", "--rm", "-u", f"{os.getuid()}:{os.getgid()}", "-e", "HOME=/tmp",
                "-v", f"{workdir}:{workdir}", "-w", str(workdir), IMAGE, "kicad-cli"]
    return None


def fab(pcb: Path, out: Path, picture: tuple = (2000, 420, 3.2)) -> str:
    """Check `pcb` and write its fab set under `out`. Returns a one-line summary; raises on a rule violation.
    `picture` is the top and bottom pictures' width, height and zoom: the default frames a long narrow board."""
    pcb, out = pcb.resolve(), out.resolve()
    root = pcb.parent
    assert out.is_relative_to(root), "fab output must sit under the board's folder"
    cli = _runner(root)
    if cli is None:
        return "pcbfab: no kicad-cli on this box, skipped"
    if out.exists():
        shutil.rmtree(out)
    gerbers = out / "gerbers"
    gerbers.mkdir(parents=True)

    def run(*args: str) -> None:
        r = subprocess.run([*cli, *args], capture_output=True, text=True)
        if r.returncode:
            raise RuntimeError(f"kicad-cli {' '.join(args)}\n{r.stdout}{r.stderr}")

    rules = pcb.with_suffix(".kicad_dru")
    rules.write_text(OSHPARK_RULES)
    report = out / "drc.json"
    run("pcb", "drc", "--severity-all", "--format", "json", "-o", str(report), str(pcb))
    drc = json.loads(report.read_text())
    found = [v for v in drc.get("violations", []) + drc.get("unconnected_items", [])
             if v["type"] != "lib_footprint_issues"]   # generated boards carry their footprints inline
    if found:
        raise RuntimeError("rule check: " + "; ".join(f"{v['type']}: {v['description']}" for v in found))
    report.unlink()

    run("pcb", "export", "gerbers", "-o", str(gerbers) + "/", "--layers", LAYERS, "--subtract-soldermask", str(pcb))
    run("pcb", "export", "drill", "-o", str(gerbers) + "/", "--format", "excellon", "--drill-origin", "absolute",
        "--excellon-units", "mm", "--excellon-zeros-format", "decimal", "--excellon-oval-format", "alternate", str(pcb))
    for job in gerbers.glob("*.gbrjob"):
        job.unlink()
    files = sorted(gerbers.iterdir())
    bundle = out / f"{pcb.stem}-gerbers.zip"
    with zipfile.ZipFile(bundle, "w", zipfile.ZIP_DEFLATED) as z:
        for f in files:
            z.writestr(zipfile.ZipInfo(f.name, (2020, 1, 1, 0, 0, 0)), f.read_bytes())  # fixed date: stable zip
    for side in ("top", "bottom"):
        run("pcb", "render", "--side", side, "--quality", "basic", "--background", "opaque",
            "-w", str(picture[0]), "-h", str(picture[1]), "--zoom", str(picture[2]), "-o", str(out / f"{side}.png"), str(pcb))
    return f"pcbfab: rule check clean, {len(files)} files in {bundle.relative_to(root)}"


def erc(sch: Path) -> tuple[list[str], dict[str, list[str]]] | None:
    """KiCad's own reading of `sch`: every electrical rule violation, warnings included, and its nets as
    {net: ["U1.3", ...]}. None when the box lacks KiCad."""
    sch = sch.resolve()
    cli = _runner(sch.parent)
    if cli is None:
        return None
    with tempfile.TemporaryDirectory(dir=sch.parent, prefix="_erc") as tmp:
        report, netlist = Path(tmp) / "erc.json", Path(tmp) / "nets.xml"
        for args in (["erc", "--severity-all", "--format", "json", "-o", str(report)],
                     ["export", "netlist", "--format", "kicadxml", "-o", str(netlist)]):
            r = subprocess.run([*cli, "sch", *args, str(sch)], capture_output=True, text=True)
            if r.returncode:
                raise RuntimeError(f"kicad-cli sch {' '.join(args)}\n{r.stdout}{r.stderr}")
        found = [f"{v['severity']} {v['type']}: {v['description']} ({'; '.join(i['description'] for i in v['items'])})"
                 for sheet in json.loads(report.read_text())["sheets"] for v in sheet["violations"]]
        nets = {net.get("name").lstrip("/"): sorted(f"{n.get('ref')}.{n.get('pin')}" for n in net.iter("node"))
                for net in ET.parse(netlist).getroot().iter("net")}
    return found, nets


def schematic(sch: Path) -> str:
    """Check `sch`, then write nets.csv and a picture beside it. Returns a one-line summary; raises on a violation."""
    sch = sch.resolve()
    read = erc(sch)
    if read is None:
        return "pcbfab: no kicad-cli on this box, skipped"
    found, nets = read
    if found:
        raise RuntimeError("electrical rule check:\n" + "\n".join(found))
    with (sch.parent / "nets.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["net", "pins"])
        w.writerows([name, " ".join(pins)] for name, pins in sorted(nets.items()))
    done = f"pcbfab: electrical rule check clean, {len(nets)} nets"
    if not shutil.which("pdftoppm"):
        return done + "; no pdftoppm on this box, picture skipped"
    with tempfile.TemporaryDirectory(dir=sch.parent, prefix="_pdf") as tmp:
        pdf = Path(tmp) / "sch.pdf"
        r = subprocess.run([*_runner(sch.parent), "sch", "export", "pdf", "-o", str(pdf), str(sch)], capture_output=True, text=True)
        if r.returncode:
            raise RuntimeError(f"kicad-cli sch export pdf\n{r.stdout}{r.stderr}")
        subprocess.run(["pdftoppm", "-r", "150", "-singlefile", "-png", str(pdf), str(sch.with_suffix(""))], check=True)
    return done


def render3d(pcb: Path, png: Path, rotate: str = "-50,0,-25", zoom: float = 1.5) -> bool:
    """Perspective picture of `pcb` with whatever 3D models its footprints name. False when the box lacks KiCad."""
    pcb, png = pcb.resolve(), png.resolve()
    root = pcb.parent
    assert png.is_relative_to(root), "the picture must sit under the board's folder"
    cli = _runner(root)
    if cli is None:
        return False
    r = subprocess.run([*cli, "pcb", "render", "--quality", "high", "--background", "opaque", "--perspective", "--floor",
                        "--rotate", rotate, "--zoom", str(zoom), "-w", "2000", "-h", "1000", "-o", str(png), str(pcb)],
                       capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stdout + r.stderr)
    return True
