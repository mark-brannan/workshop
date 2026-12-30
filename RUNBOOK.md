# Runbook

What you can run yourself, by task. Every command works from any directory
once `~/workshop/setup.sh` has put `shop` on PATH. `shop` with no arguments
prints the list; `shop watch <cmd> --help` prints each one's flags.

## At a glance

| I want to… | Run |
|---|---|
| see which tools this box has | `shop doctor` |
| rebuild every part | `shop build` |
| rebuild one part (STL, 3MF, PNG) | `shop build projects/<slug>` |
| get a link to a part's 3D view | `shop view projects/<slug>` |
| check a part from six sides | `shop views projects/<slug>/model.scad <view>` |
| print a thin fit-check before the real part | `shop gauge projects/<slug> "mount()" <z_plate> [<z_wall>]` |
| slice a 3MF to g-code, no GUI | `orca-slicer --slice 0 --outputdir <dir> <file.3mf>` |
| check sliced g-code for a piece printed on air | `shop floating <file.gcode>` |
| run every test | `uv run pytest -q` (from `~/workshop`) |
| see what the printer is doing | `shop printer` |
| see what each job used and cost | `shop ledger` |
| check a job before starting it | `shop watch preflight <file.gcode> --plate epoxy --vents closed` |
| heat-soak for an ASA or ABS job | `shop watch soak <file.gcode> --plate epoxy` |
| start a job safely | `shop watch start <file.gcode> --plate epoxy --vents closed` |
| start a job and watch it to the end; a cheap model checks each frame | `shop watch <file.gcode>` |
| watch whatever is printing now | `shop watch` |
| watch a running job, frame by frame | `shop watch next` |
| stop everything in the shop now: every watcher on this box, then every printer | `shop stop` (no virtualenv: `python3 src/shop/stop.py`) |
| stop the printers only, or one by name | `shop printer stop`, `shop printer stop k2` |
| see each printer's state and whether the cord is pulled | `shop stop status` |
| let jobs start again after a pull (yours, never an agent's) | `shop stop reset` |
| grab the camera frame after a layer | `shop watch frame <layer> out.jpg` |
| switch the outside exhaust fan, or purge the chamber air | `shop vent on`, `shop vent off`, `shop vent purge [--min N]` |
| ask whether the bed is clear now, job or none | `shop bed-clear` (or `shop bed-clear out.jpg` for a frame from elsewhere) |
| find the Fusion scripts folder | `shop fusion` |
| see which parts plug into other repos | `shop related` |

`<file.gcode>` is the name as the printer lists it (what OrcaSlicer uploaded),
not a path on this box.

## Make a part

```
shop build projects/<slug>
```

Writes `projects/<slug>/out/`: the 3MF to print, the STL, and a PNG to look at.
Warnings, never failures: a flat overhang and its unsupported span; a place
that starts in mid-air (a downward tip, a wedge hanging below its neighbour,
an island), with its z, x/y extent and length; a mesh that is not a closed
solid; revision debris, the leftovers of a model built up box by box (a stub
cut from a run, square, 45° and rounded breaks mixed on one kind of edge, a
curved cut meeting a face at a sharp edge, a ledge under a line wide), with
its body and x, y, z; geometry that changed when no `.scad` did; and, for a 3MF carrying
saved Orca settings, Orca's own warnings and any bridge in its g-code longer
than 10 mm. A 3MF you
saved from OrcaSlicer keeps its settings across a rebuild; when the mesh
changed, the old one is kept under `out/printed/`.

A project with a KiCad board (`one-wire-bus-board`) also writes its Gerbers,
drill file and upload zip on build. One with a KiCad schematic
(`masthead-sky-sensor`) stops on any electrical rule violation, then writes its net list and picture.

## Check a joint before printing it

Four checks, run from a project's test file; all but the screw's work on the meshes
that get printed. Each prints its finding under `uv run pytest -s`; none fails a build because a
part is weak or loose. Every strength number is pencil until a printed part has
been tried in the vise and the two compared.

**Which way does it come off?** `shop.held.check_held(name, part, {mate: mesh}, loads={...})`,
with the part seated; print `format_held`. Form closure means geometry alone
blocks a direction. FREE means only friction, gravity or a spring holds the
part that way (force closure). Play is slip, not freedom. Include every body
that stays put, screw heads too: they can change the answer. What to do with a
service load that reads "friction only" is in AGENTS.md (Measurements and
fits). Parts are taken as rigid, so a snap that bends reads as blocked.
`projects/k2-nozzle-wiper/test_held.py` is one to copy.

**Does it move clear?** `shop.travel.check_travel(name, part, {wall: mesh}, Hinge(...) or Slide(...))`
sweeps a part through its travel and reports the clear range and the first
contact. Give the viewer's `Body` the same joint and the 3D view draws a slider
for it.

**Will this arm hold?** `shop snap <length> <thickness> <width> <flex> [ASA|ASA-CF|ABS]`
gives the strain at a plain arm's root against the plastic's limit, lying along
the layers and standing up across them. For a real part,
`shop.strength.check_arm` cuts the arm's sections from its mesh in its print
pose, and `check_joint` estimates the pull that opens a dovetail or cleat;
`projects/k2-clip-in-filament-buffer-side-mount/test_strength.py` is one to
copy. The formulas and material figures, each with its source, are in
`src/shop/formulas/`.

**Will this screw hold?** `shop pull <diameter> <engagement> [ASA|ASA-CF|ABS] [--hole D] [--boss D] [--flat] [--insert]`
gives the pull that strips a screw or a printed thread, or draws a heat-set
insert, and whether its boss comes off the floor first. `--flat` is a hole lying
along the layers. An insert's range is wide because makers' tests are.
`shop.pullout.check_pull` is the same from a test;
`tests/test_pullout_trial.py` is one to copy.

## Breakaway fins

Heuristics for the print stage, not rules; the order of choices is in
AGENTS.md (Conventions). A fin is a thin upright wall under an overhang, or
under a part that would tip, that snaps off after the print.

- One fin where one will do. Report the fins' volume beside the part's.
- A part tilted, or standing on a narrow foot, gets fins that reach to, or
  just past, the point under its centre of mass. An educated guess is enough.
- A fin stops a gap short of the part and touches only at small ribs.
- A fin stands on a full brim: the slicer's, a painted one, or a foot modelled as its brim. Brim ears are not
  enough for a fin (owner, 2026-12-06; best-practices.md, Breakaway supports).
- The outermost fin sits just inside a free edge; the lip past the last fin
  curls.
- Fins and part are separate objects in the 3MF, so the ribs touch the part
  and never weld to it.
- Layer height equals the rib height, or a rib slices as a layer and a half.

Numbers, at a 0.4 nozzle and 0.2 layers. All pencil: borrowed from
[support-fins](https://github.com/gittrahan/support-fins) (MIT), whose
authors printed them in PLA and PETG; none is yet printed here, and its ASA
prints ran on the PLA numbers.

| What | Number |
|---|---|
| Flat span left bare, printed slow | about 12 mm between supports; a bore of 6 mm or less bridges |
| What counts as an overhang | steeper than 45°; a face at exactly 45° does not; a patch under 12 mm² is ignored |
| Fin thickness | 1.0, two lines; a single line slices unreliably |
| Gap under the part | 0.2; PETG 0.3 |
| Gap beside the part | 0.35, never under 0.2 |
| Gap under a fin that stands on the part | 0.2 |
| Fin top | narrows from 1.0 to 0.6 over its last 1.5, at 55° or steeper |
| Ribs | one layer tall, 0.5 wide, about every 5 mm, closer near each end; three or more to a fin |
| Where ribs go | under a sloped underside; a flat one bridges onto the fin top across the gap |
| Foot | 0.6 high; each side 0.12 of the fin's height, between 1.6 and 3.0 |
| Free edge | outermost fin 0.6 in from it |
| Short fin | 7 or longer; no taller than 6 times its length |
| Tall fin | past about 100 it sways: a pair of buttresses every 30 |

A second opinion on where fins go and how few: run that project's
command-line tool on the bare part in its print pose, and compare its fins
with the modelled ones. `support-fins` comes from
`scripts/install-support-fins` (`setup.sh` runs it; README "New box"). It needs Node 20.10 or later and says how to get it if the box
lacks it; `shop doctor` shows whether the box has the tool.

```
support-fins part.stl --fins-only --gap 0.3
```

It writes `part-fins-only.stl` beside the part, lined up with it, or says
"no fins, nothing written".

It has no rule for tipping: a part with nothing steeper than 45° gets no
fins from it, however it stands.

## Slice headless

`orca-slicer` is a native OrcaSlicer, the same version as the user's
Windows install, installed by `setup.sh` (README "New box"). On a
Mac the user's presets are in `~/Library/Application Support/OrcaSlicer/user/`
(system presets are packed in `system/*.opc`); copy that folder as `--datadir`.

The CLI cannot resolve a preset's `inherits` from those packed bundles, so a
user preset file passed to `--load-settings` fails ("Preset was not found in
the loaded bundle"). Name a shared profile, or a 3MF saved from OrcaSlicer:

```
shop slice asa projects/<slug>/out/<slug>_scad.3mf projects/<slug>/out [--bed "Textured PEI Plate"]
```

| Name | Settings |
|---|---|
| `asa` | 0.20 layers, 6 walls, 20% infill, full 5 mm brim; the 2026-12-10 wire spool holder's, but the part fan at the shop's cap of 30, where that print ran at 80 |
| `asa-cf` | 0.24 layers, 5 walls, 40% infill, full 10 mm brim; from one print only, the 2026-11-29 heater-fan box |
| `<saved.3mf>` | that project's own |

It leaves `<slug>_scad.3mf` carrying those settings (kept by the next `shop
build`) and `<slug>_scad.gcode`, prints the g-code header, then Orca's
warnings on the kept 3MF; exit 0 is a clean slice. A saved project to borrow for
K2 Plus PETG at 0.20 Strength, `projects/shower-sump-platform/out/shower-sump-platform_scad.3mf`.
The raw CLI slices with the settings carried in a 3MF saved from OrcaSlicer,
so slice the user's saved project, not a bare mesh:

```
orca-slicer --datadir <scratch>/orca --slice 0 --outputdir <scratch> --export-3mf sliced.3mf <file.3mf>
```

Writes `plate_<n>.gcode` and the sliced 3MF to `--outputdir`, and `result.json`
(`"return_code": 0` on success) to the current directory, so run it from the
scratch dir. `--datadir` keeps the run from touching any GUI config. Check the
g-code header (`; printer_model`, `; filament_type`, `; total layers count`)
before uploading it.

## Print a high-temperature job (ASA, ABS)

The order the printer notes earned the hard way
([printer-notes.md](projects/k2-plus-mods/printer-notes.md)):

1. **Preflight.** Read-only; add `--fix` to send the fixes it names (Z lift, feed setting).
   Example output, trimmed:
   ```
   shop watch preflight box.gcode --plate epoxy --vents closed
   ```
   ```
     ok    printer ready, job complete
     ok    file ASA-CF, bed 90, height 102.4 mm
     FAIL  Z 2.00 below 10: homing XY here drags the nozzle   fix: G90...
     ok    plate epoxy: no published rating, bed 90 (ASA-CF finished at 90 twice here)
     ok    rear vents closed
     ok    spool job, CFS printing off
     ok    macro HEAT_HOLD
     ok    macro BED_VIEW
     ok    patch: chamber check re-arms (verify_heater.py)
   preflight FAIL (1)
   ```
2. **Soak.** To the file's own chamber temperature (the slicer's chamber
   setting; 50 °C if an ASA or ABS file names none; PETG and PLA skip it). Passes once the chamber is within 1 °C of
   it and the bed has held target 15 min. Passes in under a minute when the
   printer's history shows bed and chamber hot all along; ~45 min from cold. Refuses a bed over the plate's rating unless `--over-rating`.
   ```
   shop watch soak box.gcode --plate epoxy
   ```
3. **Start.** Runs preflight with fixes, re-sends the CFS setting the screen
   undoes when idle, starts the job, and checks it is printing within 60 s.
   Add `--cfs` to feed from the CFS; the default is the spool.
   ```
   shop watch start box.gcode --plate epoxy --vents closed
   ```
4. **Watch.** Run it again after each frame until it says `DONE`:
   ```
   shop watch next [--plate epoxy --vents closed [--cfs]]
   ```
   | It prints | Exit | Means |
   |---|---|---|
   | `watch CHECKPOINT layer 10 of 529: ~/.local/state/print-watch/box/layer-0010.jpg` | 0 | look at the frame, then run it again |
   | `watch RECOVER 1/2: key22 before layer 1; restarting Klipper and the job` | — | a known fault before layer 1; it carries on by itself |
   | `watch FAULT at layer 212: key836; …` | 1 | your call: the printer is left as it is |
   | `watch DONE: job complete at layer 529` | 3 | finished |

   Without `--plate` and `--vents`, a fault before layer 1 is reported, not restarted.
   Frames come after layers 2 and 10, then whenever 15 minutes of print time
   have passed since the last frame, however many layers. While a part over the
   tip ratio is printing (taller than 2.5 times its mean foot, read from the kept
   3MF the job was sliced from), they also come about every 10 layers, up to that
   part's top. The first `next` of a job prints each such part's height, mean
   foot and ratio. With no matching 3MF it says so, and the frames come as usual.
   A part taller than 60 mm slows linearly to 70% speed at its top (`M220`); `--no-taper` turns
   that off, `--taper-from` and `--taper-to` move it. The taper only runs while
   `next` is running. Nothing here ever cancels a print.

An agent can run the same steps: the `print-watch` skill
(`.claude/skills/print-watch/SKILL.md`) is the agent's version of this section.

## Filament ledger

```
shop ledger [--last 20] [--price 30]
```

Copies the printer's job history into `~/.local/share/shop/ledger.jsonl`
(under `$XDG_DATA_HOME` if set), then prints the last jobs and a summary of
the whole file. The file is outside the repo and keeps jobs the printer has
forgotten, so it outlives a factory reset. Trimmed:

```
2026-12-03 04:02  cancelled             0.0 g   0.00   0:00  ASA      k2-nozzle-wiper_gauge-spring.gcode
2026-12-03 04:25  completed             4.9 g   0.15   0:21  ASA      k2-nozzle-wiper_gauge-spring.gcode

total    540 jobs  ~12566.7 g  cost 377.00  485:16 printing
price    30 per kg, profile default: not what any spool cost
status   completed         ~11952.6 g   401 jobs
         cancelled           ~489.3 g    71 jobs
material PETG               ~3267.3 g   155 jobs
         ABS                 2708.9 g   113 jobs
completed jobs, grams: min 0.6  median 13.5  90th percentile 76.4  max 326.7
```

`~` marks grams estimated from length, for a job that carries no sliced
weight. `shop ledger pull` only updates the file; `--no-pull` prints it
without asking the printer. With the printer off it says the pull failed
and prints the file.

`shop slice` ends its header lines with a quote read from the g-code:

```
  quote: 5.44 g  cost 0.16 at 30 per kg (profile price)  36m 52s
```

then one line per bridge in the g-code, and a warning for any over 10 mm long:

```
  bridge at z 58.8: 57.4 mm long, x 101.0 to 158.4, y 27.8 to 30.2, strokes up to 2.4 mm
```

## On the printer's own console

Macros from [`k2-plus-mods`](projects/k2-plus-mods/), typed in the web console
or sent over Moonraker:

| Macro | Does |
|---|---|
| `HEAT_HOLD BED=90 CHAMBER=50` | hold bed and chamber (120 min timer); a morning preheat |
| `HEAT_HOLD_OFF` | end the hold |
| `BED_VIEW` | bring the bed up to the camera (never closer than 10 mm) |

When Klipper is stuck (shutdown, a job stuck "printing" at layer 0):
`ssh root@192.168.0.190 /etc/init.d/klipper restart`, wait a minute, then
`shop printer` to check it stayed ready.
