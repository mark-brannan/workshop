"""``shop``: the workshop on PATH.

    shop build [-j N] [projects/<slug> ... plates/<name>.plate ...]   build every project, or the ones named, N at once, then their plates
    shop gauge projects/<slug> "mount()" <z_plate> [<z_wall>]   a thin fit-check part sliced from the model
    shop plate plates/<name>.plate     many parts' STLs packed onto one K2 Plus plate (3MF)
    shop slice <asa|asa-cf|settings.3mf> <model.3mf> <outdir>   graft a shared profile's or a saved Orca project's settings
                                       onto a model, slice, keep both
    shop floating <file.gcode> [...]   pieces of a layer with nothing printed under them; exit 1 when a file has one
    shop views <file.scad> <view> [out.png] [-D k=v ...]   six labelled views of one model view, montaged
    shop widget projects/<slug> [name]  an inline 3D view, as HTML for the chat's widget; name picks out/<slug>_<name>_3d.html
    shop view projects/<slug> [name]   a link to click: the project's 3D view (or any out/ file), served on localhost
    shop measure <mesh> [--at x|y|z=<h>] [--holes z[=<h>,..]] [--between z=<a>,<b>]   a mesh's box, sections, holes and distances
    shop snap <length> <thickness> <width> <flex> [material] [--lead DEG] [--return DEG]   will a snap arm stand that flex?
    shop pull <diameter> <engagement> [material] [--hole D] [--boss D] [--flat] [--insert]   what pulls a screw or an insert out of a print?
    shop doctor                        which shop tools this box has
    shop printer                       K2 Plus status (read-only)
    shop printer events [klippy.log]   bed drops, shutdowns, restarts and job starts from klippy.log (read-only)
    shop printer gcode <MACRO>         send one macro from a named list (BOX_NOZZLE_CLEAN); refused during a job
    shop printer stop [name]           stop every printer, or one by name (k2): emergency stop, then confirms shutdown
    shop stop                          stop everything in the shop: every printer, then every shop watch on this box
    shop ledger [pull] [--last N]      K2 Plus filament and cost per job, kept in a file outside the repo (read-only)
    shop watch preflight|upload|soak|start|next <file>   K2 Plus job preflight, upload, heat soak, start, watch;
                                       a watched job's end, and a fault soon after it, go into print-status.md
    shop watch frame <layer> <out.jpg>   the camera frame after a layer
    shop vent [on|off|purge [--min N]|plan <material>]   the workshop's outside exhaust fan, through Home Assistant
    shop bed-clear [frame.jpg]         is the bed clear? grabs a frame now when none given; exit 0 only on CLEAR
    shop fusion                      the folder to add in Fusion's Scripts panel
    shop related                       projects and the related-repo paths they link
"""

from __future__ import annotations

import subprocess
import sys

from . import build
from .tools import detect

FUSION = build.ROOT / "fusion"


def _fusion_path() -> str:
    try:  # Fusion runs on Windows; from WSL it wants the \\wsl.localhost form
        return subprocess.run(["wslpath", "-w", str(FUSION)], check=True, capture_output=True, text=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return str(FUSION)


def doctor() -> int:
    print(f"workshop  {build.ROOT}")
    for t in detect():
        print(f"{t.name:11s} {'yes' if t.path else '-  '}  {t.role:22s} {t.path or ''}")
    return 0


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    cmd, rest = (args[0], args[1:]) if args else ("help", [])
    if cmd == "build":
        return build.main(["shop build", *rest])
    if cmd == "gauge":
        from . import gauge

        return gauge.main(rest)
    if cmd == "plate":
        from . import plate

        return plate.main(rest)
    if cmd == "slice":
        from . import orcaslice

        return orcaslice.main(rest)
    if cmd == "floating":
        from . import floating

        return floating.main(rest)
    if cmd == "views":
        from . import views

        return views.main(rest)
    if cmd == "widget":
        from . import widget

        return widget.main(rest)
    if cmd == "view":
        from . import view

        return view.main(rest)
    if cmd == "measure":
        from . import measure

        return measure.main(rest)
    if cmd == "snap":
        from . import strength

        return strength.main(rest)
    if cmd == "pull":
        from . import pullout

        return pullout.main(rest)
    if cmd == "doctor":
        return doctor()
    if cmd == "printer":
        if rest[:1] == ["stop"]:
            from . import stop

            return stop.printer_main(rest[1:])
        from . import printer

        return printer.main(rest)
    if cmd == "ledger":
        from . import ledger

        return ledger.main(rest)
    if cmd == "watch":
        from . import printwatch

        return printwatch.main(rest)
    if cmd == "stop":
        from . import stop

        return stop.main(rest)
    if cmd == "vent":
        from . import vent

        return vent.main(rest)
    if cmd == "bed-clear":
        from . import bedclear

        return bedclear.main(rest)
    if cmd == "related":
        from . import related

        return related.main()
    if cmd == "fusion":
        base = _fusion_path()
        sep = "\\" if "\\" in base else "/"
        for d in sorted(p for p in FUSION.iterdir() if p.is_dir()):
            print(f"{d.name:12s} {base}{sep}{d.name}")
        return 0
    print(__doc__.strip())
    return 0 if cmd in ("help", "-h", "--help") else 2


if __name__ == "__main__":
    sys.exit(main())
