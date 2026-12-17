# workshop
My home workshop stuff.

Rules for the agent are in `AGENTS.md` (not here!)

Machines are in `equipment.md`

## Layout

| Path | What |
|---|---|
| `src/shop/` | Helpers: export every format at once, headless PNG render, test loader |
| `projects/<slug>/` | One part each: `README.md`, `model.py` or `model.scad`, `test_model.py`, `out/` |
| `fusion/` | Fusion 360 scripts, run inside Fusion |
| `projects/calibration/` | First real project: fit numbers for the printer and laser |
| `.github/workflows/build.yml` | Tests and builds every Python model on push |

## Setup

    ~/workshop/setup.sh     # puts `shop` on PATH and installs what the box lacks; yadm bootstrap runs it

Then `shop build`, `shop doctor` (which tools this box has), `shop fusion`
(the folder to add in Fusion's Scripts panel) from any directory.

## New box

Every tool the workshop needs. `setup.sh` checks each, runs the install script for a
missing one that has a script, and exits non-zero naming every tool still missing.
`WORKSHOP_NO_INSTALL=1 ./setup.sh` only reports. Install scripts live outside any
worktree, once per box, and pin versions; `install-orcaslicer-linux` runs `sudo apt-get`
for libwebkit2gtk.

| Tool | Needed for | Install |
|---|---|---|
| uv | `shop`, every build, the andon cord (`scripts/workshop-andon`) | `brew install uv`; Linux: https://docs.astral.sh/uv/ (onto a PATH that cron and non-interactive ssh see). `setup.sh` stops without it |
| OpenSCAD + BOSL2 | `.scad` models, `shop build`, `shop views` | `scripts/install-openscad-linux` or `scripts/install-openscad-mac` |
| OrcaSlicer | headless slicing, `shop slice`, `shop plate` | `scripts/install-orcaslicer-linux` or `scripts/install-orcaslicer-mac` |
| node 20.10+ | `support-fins` | `brew install node`; `sudo apt install nodejs` |
| support-fins | fin second opinion | `scripts/install-support-fins` |
| ffmpeg | camera frames (`src/shop/camera.py`) | `brew install ffmpeg`; `sudo apt install ffmpeg` |
| ImageMagick (`montage`) | `shop views` montage | `brew install imagemagick`; `sudo apt install imagemagick` |
| kicad-cli, or docker | Gerbers for a KiCad board (`src/shop/pcbfab.py`) | `brew install --cask kicad`; `sudo apt install kicad`; or docker |

Also called when present: `claude` (`bedclear.py`), `asks` (`printwatch.py`), `ssh` to the printer.
Not installed by `setup.sh`: LightBurn, Fusion 360 (`shop doctor` shows them), and on a
Windows host the user's OrcaSlicer GUI.

## Commands

[`RUNBOOK.md`](RUNBOOK.md) is every `shop` command by task, printing included.

    uv sync
    uv run python -m shop.build                      # every project, .py and .scad alike
    uv run python -m shop.build projects/esp32-freenove-universal-mount  # one project
    uv run pytest -q
    shop views projects/<slug>/model.scad <view>   # six labelled OpenSCAD views, montaged into out/

`.scad` models build through whatever OpenSCAD the box has (`src/shop/scad.py`);
on WSL the Windows Nightly is preferred when installed. `projects/README-ab.md` is the measured
OpenSCAD vs build123d comparison on two demo parts (since removed; see git history).

