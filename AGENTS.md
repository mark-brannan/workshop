# workshop

Code-first CAD so an agent can design, test and render physical parts with
minimal human toil. The user designs by sending a photo of a real object, caliper
measurements and a brief. **Calipers are truth; the photo is topology.**
A measured object that will be mounted, clamped or fitted again goes in the
library (`src/shop/`) so the second mount costs nothing.
Its dimensions, part number and their source go in [`parts.md`](parts.md) the day they are measured.

## Tools and roles

| Tool | Role | Here |
|---|---|---|
| OpenSCAD + BOSL2 | Default modeller, the happy path | Whatever install the box has, found by `src/shop/scad.py` (`shop build`). On Linux and WSL, a native `openscad` on PATH with BOSL2, installed once per box by `scripts/install-openscad-linux`, outside any worktree; never install a private copy in a scratch dir or worktree. The Windows install is never picked on its own (unsigned, so Smart App Control blocks it); only `OPENSCAD=` selects it. On a Mac: `brew install uv`, then `scripts/install-openscad-mac` once per box (cask `openscad@snapshot`, Manifold; BOSL2 in `~/Documents/OpenSCAD/libraries/BOSL2`); without it the scad tests skip. A/B against build123d: `projects/README-ab.md` |
| build123d | True fillets on arbitrary edges, STEP export | `uv` project, headless |
| Render helper | PNG of every build (`src/shop/render.py`) | pyvista off-screen |
| OrcaSlicer | Front-end for print; headless slicing | The user's GUI is the Windows install. Agents slice with a native `orca-slicer` on PATH, installed once per box by `scripts/install-orcaslicer-linux` (Linux, WSL) or `scripts/install-orcaslicer-mac` (Mac, beside the GUI's app) at the Windows install's version (RUNBOOK: Slice headless) |
| LightBurn | Front-end for laser | workshop Mac |
| VS Code | Reads hand-written g-code for the router | |
| Fusion 360 | Not used unless a 3D-contour CAM job appears | |
| Fusion scripts | STL merge to STEP (`fusion/merge_stl/`), run inside Fusion | `shop fusion` prints the folder to add |

## Deliverables by destination

| Destination | Deliverable |
|---|---|
| Cut (laser) | DXF, layer names mapping to LightBurn layers |
| Print | 3MF or STL |
| Tweak | A parameter: OpenSCAD Customizer or chat |
| Read | PNG render or dimensioned PDF |

SVG is an intermediate only; never the deliverable handed to the user.

## Conventions

- Millimetres. Z up.
- Print orientation is the model orientation unless the project README says otherwise.
- A plate of several parts is one 3MF holding one object per part, never one merged object, so each can be moved in the slicer. `shop build` writes a model's separate bodies as separate objects; `shop plate` does the same.
- Every object in a 3MF has a descriptive name for the part it is (`enclosure`, `lid`, `gauge-m3-boss`), never a tool default such as "OpenSCAD Model" or a bare index. A model names its bodies on a `// parts: a, b, c` line (front to back, then left to right); `shop build` warns when the count is off.
- Parts that go together and print together (an enclosure and its lid) share one 3MF, one object each. A part that prints on its own, at a different time (a gauge), gets its own 3MF; a related set of gauges may share one.
- A print job holds what was asked for, no more. Where the session carries a spool signal ("near the end of a spool", "small items", a singular noun), the job holds only what was named, its sliced grams are set against what is left on the spool, and anything more is asked about first.
- The model comes first; supports come last. A part is modelled as the object it is. Nothing is added or changed for the printer (slope, teardrop, gusset, support) until the user opens the print stage. Until then `shop build`'s overhang warnings are notes, not work.
- At the print stage each overhang gets the least that prints it, in this order:
  1. Nothing. A short span, a small round hole, or a face nobody sees or mates against prints bare, and a rough underside is accepted.
  2. The part turned, where another pose prints it. A 45° tilt on breakaway fins is one such pose: it can add strength, and it settles a choice between two flat faces that would each overhang on the bed.
  3. A breakaway support: a fin, corbel or stub, as few and as little plastic as will hold. One fin before several. It stands a gap clear of the part and touches it only at small ribs, never along its whole length; it stands on a foot, a brim, or the part below it.
  4. A change to the part's own shape for the printer's sake (45° roof, hexagonal hole, split). It changes the design, so it needs the user's yes.

  The rungs are weighed, not climbed blindly: a flat span of 10 to 20 mm may print bare and slow, and a chamfer or a fin is still weighed against it. Spans, gaps and fin sizes are heuristics, in RUNBOOK: Breakaway fins.

  The README lists each overhang and its rung. Supports are modelled, not left to the slicer. `shop build` warns on a flat overhang with its unsupported span; it never fails.
- Soft edges are offered for the part's own sake: strength, the hand, the look. While modelling, the agent looks for reasonable places for a fillet, a rounded edge, a chamfer or 45° in an inside corner, and now and then a gusset, and offers them, shown on the part. The easy ones are offered without waiting to be asked; none is added unasked, and holding up an overhang is rarely the only reason for one. A downward-facing edge takes a 45° chamfer, since a fillet goes flat at its foot; vertical and upward edges take fillets.
- Every feature grows from the layer below it by at least one line width (~0.45 mm), never from a sliver, an edge or a point: a lip or hook stands on its rib's full width and leans out at 45°. The slicer drops what is narrower than a line, and the layer above it floats. A feature may end in an edge or a point; it may not start from one. A breakaway support obeys this too: it is weak where it touches the part, never where it stands. `shop build` prints OrcaSlicer's own warnings for each 3MF that carries saved Orca settings.
- A part stands on its foot: no taller than about 2.5 times its foot's mean width (bed contact over its length), or it gets a wider foot, and a full outer brim on a round or narrow foot; brim ears only where it has sharp corners. A full brim grips the part's whole first-layer outline: the slicer's outer brim, or a modelled one hugging that outline; a ring that touches it at a few corners is not one. `shop build` warns on a part that may tip; `shop slice` refuses a part over the ratio without a full brim, and only the user's word overrides it (`--tip-ok`).
- Inside corners get a fillet where the mating object allows; square only where it must be. Inside a rounded outside corner the inside radius is the outside radius less the wall. `shop build` warns where a wall narrows under one line.
- A cable-tie point is a slit, a staple (a bar over a recess) or a gentle curve, never a V or teardrop. A slit's long side is square to the tie's run where it enters, and every edge the tie bends round is rounded or smooth. Draw the tie's path on the part before the print.
- Prefer a method that builds the same mesh every time over one that doesn't, where either will do. `minkowski()` of non-convex shapes is one that doesn't: on Manifold its mesh changes from run to run and is often not a closed solid. `shop build` warns on a mesh that is not a closed solid, and on geometry that changed when no `.scad` did.
- Parameters at the top of every model: a dataclass (Python) or Customizer-commented variables (OpenSCAD).
- Every model has a test file asserting bounding box, a volume window and feature counts.
- Every build writes a PNG; the agent looks at it before reporting.
- A plate-like part whose hole spacing or fit against a measured object is unproven gets a `part-gauge.scad`, and the gauge prints first. By default it is sliced from the model: `shop gauge projects/<slug> "mount()" <z_plate> [<z_wall>]`. It is hand-written where the gauge should drop features or save plastic. Which fits a gauge covers, and who decides to skip it: Measurements and fits.

## Best practices

[`best-practices.md`](best-practices.md) holds what the trades know about the features drawn here, and what this shop has found by trying them: knowledge to weigh, not rules.
Before drawing a joint or mechanism a trade already makes (a dovetail, a snap, a hinge, a thread), read its entry. Where there is none, say what the trade does, marked as borrowed, before drawing, and add the entry.

## Fit numbers (calibration)

All unmeasured. `projects/calibration/` fills this table. **Nothing ships on a guess.**

| Row | Value | Source |
|---|---|---|
| K2 Plus hole clearance (ASA) | unmeasured | |
| K2 Plus press fit | unmeasured | |
| K2 Plus horizontal expansion | unmeasured | |
| K40 kerf, 3 mm ply | unmeasured | |
| K40 kerf, 3 mm acrylic | unmeasured | |
| Router end-mill runout | unmeasured | |

## Measurements and fits

A dimension is in pen or in pencil. Pen: the user measured it, or said it with confidence. It is recorded the day it is given, with its date. Pencil: a guess, a feel, a listing, a vendor drawing. It is recorded as that and stays adjustable. A first design runs on pencil.

What the user says in words is kept in those words: "close, probably slightly less, like 24.5"; "all four seem fine". A feel is never rounded into a number, and a hedge is never dropped to make a row look measured.

- **A pencil dimension is weighed, not chased.** For each one a fit turns on, the README says what a millimetre of error does to the part: nothing, an edge to sand, a reprint. The agent works that out before any ask to measure. The ask is made only where the reading would change a decision or save a reprint, and it says which. An agent's wish for certainty is not a reason to ask.
- **Every mating pair names its fit and its clearance in the project README.** Slip is the default, and loose: printer tolerances, not machinist's. A pair that could land in a transition fit, or in an interference fit by accident, is flagged there. Interference is by design only. Clearances come from the fit-numbers table above as it fills; until then a clearance is pencil, generous and stated.
- **Every mating pair's test names its service loads and prints the held check.** A load that reads "friction only" is noted in the test. Agents MAY make an educated guess, from the intended use, about which loads friction is enough for. A load that looks like it needs more than friction, where the check finds only friction, SHOULD be escalated to the user.
- **Every stack has one clamp surface.** Along a screw's axis the README says which face stops the lid and what gap every other face keeps.
- **A stand-in is the part's real outline:** corners, thickness, leads. A test seats each stand-in in its cavity with the stated clearance on every axis, and runs again when a mating face changes.
- **Every unproven fit has a gauge, ready to print before the full print.** It is a thin slice of every socket not yet proven in print, whether its numbers are pen or pencil, with its corners, its holes and the real wall at any nut; a custom gauge, or a few sub-gauges, where the design warrants. Skipping the gauge is the user's call, never the agent's. The full print proves the assembly; it is the first test of a fit only when the user chose that.
- **A fit is proven by agreement, not by a print.** There is more than one way to prove a fit. Pencil moves to pen only when the user and the agent have talked over how the gauge or test print fitted and decided together.
- **Cheap prints first.** Orientation and supports are settled on a small, fast print, and every fit that print offers is tried on it and listed before the model changes.

## Derived prints

A derived print is any print that stands for the main one: a test print, a gauge, a cut-away, a subset of the parts.

- **One model.** A derived print is cut from the main model. Its part file includes the project's model and calls the modules the main assembly calls. It MUST NOT redraw a part, copy a module or pin an option. A part in a derived print SHALL NOT differ from that part in the main assembly, except by where it is cut and how it is turned (owner, 2026-12-10).
- **A support stays apart.** A breakaway support on a derived print is a body of its own; the part it holds is still the main model's part, to the cubic millimetre.
- **Its own view.** A derived print that is being talked over has a 3D view of its own, `out/<slug>_<name>_3d.html`, drawn from the derived print's own part file: as it fits and as it prints. That page shows the derived print and nothing else.
- **No extra step.** `shop build projects/<slug>` regenerates everything that follows from the model: each derived 3MF, each view, and each `plates/*.plate` that lists one of the project's parts. A change to the main `.scad` reaches all of them in that one build.
- **A test holds it.** The project's test file sets each body in the derived print against the main model's, volume and size, and fails on a part file that sets anything but `part`. `projects/k2-rear-exhaust` has one; an older project gets its own when next changed.
- **A departure is the user's call.** A gauge that drops a feature or saves plastic says so in its part file and its README, with the user's word for it.

## Repo rules

- The user says stop: `andon pull`, alone in its own call, at once. It halts every agent and machine, the shop through
  `scripts/workshop-andon`, linked once per box into `~/.config/andon/cords/`.

- A print the user asked for is never blocked or delayed by a question. Assume the printer is set up (bed clear, vents right for the material, the epoxy plate) and start; ask only on evidence to the contrary, such as a `shop bed-clear` frame that reads NOT CLEAR, and then the user's answer is final (owner, 2026-12-05). The print-watch skill's "Look before you ask" holds the steps; `shop watch start` enforces them.
  This covers the printer, not the design: where the user asked to see the model first, the start waits for their word; a soak ending or an earlier "print it" is not that word.

- Tools differ from box to box. `shop doctor` lists this one's; a build skips what the box lacks, never fails on it.

- Push to `main`. No PRs, no drafts, no "shall I commit" turns.
- A checkpoint whose next step is a print or a physical test is pushed the same turn: to `main`, or to the PR when the work is on one. No turn spent asking.
- Outputs under `out/` are committed. Git LFS only once a file passes 5 MB, not before.
- The 3MF is what the user prints and looks at. A change to a printable part is not done, and a print is never named as the next step, until `shop build projects/<slug>` has regenerated its 3MF and the commit is on `main`. A PNG render alone is not a deliverable. Check `origin/main` holds the new 3MF before saying so.
- A project is `projects/<slug>/` with `README.md` (purpose, constraints, what was measured and from what), `model.scad` or `model.py`, a test file, `out/`.

## Verification loop

Build, `uv run pytest -q`, read the PNG, then report with the picture.

### Showing a design

The rotatable 3D view is the picture that is always there. `shop build` writes `out/<slug>_3d.html` for every model: the parts as assembled where the project has an `assembly.py`, as they lie on the plate otherwise.

Every part in the view opens see-through, in every project. A part opens opaque only where the user asked for that part to (owner, 2026-12-09); its line in the code says so, and a test fails on one that does not (`tests/test_viewer.py`).

While a design is being talked over and changed in small steps, each report puts the fresh view in front of the user in the chat itself, where the channel can draw it: `shop widget projects/<slug>` prints that same view, assembled or on the plate, which the agent hands to the chat's widget whole. It travels by a throwaway `views/` branch, never `main`; `shop widget --drop` deletes the session's own at the end. The agent tries the inline view every time, even where the session nudges toward sending files (a remote-device reminder, say); the HTML page is not sent as an attachment in its place. Every turn that touched a project also ends with a link the user clicks to its fresh view: the `http://localhost` address `shop build` and `shop view projects/<slug>` print, served by one local server that both start when it is down. A Stop hook (`scripts/hooks/view-link-gate.py`) blocks a turn whose view is older than its model, whose reply lacks the link, or whose server is down (`shop view --ensure` starts it; the hook only reads), and shows the link itself when the turn ends. That page is generated, never committed, so it is built before it is shown.

One design to a view. Alternatives drawn beside each other (two depths, two joints, today's part and a rival) each get their own tab in the page, at their own origin with their own camera views and the stand-ins they are seen against, never side by side in one scene: one scene turns about one point, and a design off to its side is reached only by a camera preset. `write_viewer(..., scenes=[Scene(...), ...])` draws the tabs.

A quick 2D drawing is sometimes enough, or better: one section, one dimension, one before-and-after. It goes in place of the view or beside it. The PNG stays the agent's own check; the agent cannot turn the view.

### Asymmetric mating features

A set of mating features is asymmetric here when its mirror image is a different set: a diagonal pair of holes, an offset corner, three corners of four, a snap finger or key toward one end, a pocket on one side. Holes, fingers, ridges, keys and pockets all count. Test: flip it left to right; if a feature lands somewhere new, this section applies.

Two faces that mate see the same features from opposite sides, so one is the mirror of the other. A symmetric set forgives a model that forgets this; an asymmetric one mates one way round only. This burned several troubleshooting sessions on `din-rail-psu-mount`, `bme688-cabin-screen` and `halmet-piezo-pod`.

A hand can turn a part over; it cannot mirror it. A part's print pose and the pose it is used in differ by `rotate()` and `translate()` only, never `mirror()`, in either direction: the assembly places the printed part by a turn, and a print pose is the designed part turned. `mirror()` builds symmetric shape inside a part; it never places one. A test fails on `mirror()` applied to a printed part (`tests/test_turned_not_mirrored.py`).

Where parts mate through such features, printed to printed or printed to a measured object, the report carries both of these before any print:

- **A 3D render of the assembly**, in the pose the user will assemble it, the mating features visibly in line. It labels front and back, and which way up each part goes. The agent looks at it before sending it. Where the user's word on orientation and the model disagree, the user's word stands.
- **A fit test** on the meshes that get printed, in the pose they are used, never on the hole or feature lists in `model.scad`. It fails on the mirrored layout. `shop.testing.seated_overlap` seats one printed mesh on another and, asked, seats the mirror image too; where the mirror image seats as cleanly, the test also checks what engages. A project that prints more than one part has one; the same test file lists the older projects that get theirs when next changed.

## Sibling repo: symphony (the boat)

The boat's system docs live in symphony (public; local checkout `~/symphony`): what is installed, how it is wired, firmware, Signal K.
This repo holds the object: geometry, caliper numbers, print and cut files, and the wiring inside one box.
The seam is the box's connectors: inside is here, outside is there.
Undecided is not a home. Work goes where its purpose is: choosing something for Symphony starts in symphony, in its `research/`. A project starts here when there is a thing to make.

| Diagram | Home | Format |
|---|---|---|
| Boat wiring: DC overview, circuits, cabinet layouts | symphony `diagrams/electrical/` | `.drawio` |
| Flows, software, signal paths | symphony | `.mmd` |
| Inside one box: sensor-to-MCU hookup | here, `projects/<slug>/` | `.drawio` |
| PCB | here, `projects/<slug>/` | KiCad |
| One-off mockup nobody will edit | not committed | SVG |

- A project that plugs into another repo (symphony, home-automation, any other) has a `Related:` line in its README:
  full GitHub links to paths on that repo's `main`, or a code word for a repo this public one must not name. No relation, no line.
  `shop related` prints the index; a test fails on a link whose path left its repo's main, and on a code word the private map lacks.
- Before designing a part, read the paths on its `Related:` line; firmware, pin choices and circuits there constrain the part.
- A fact has one home. Don't copy a symphony table here; link it.

## Sibling repo: home-automation (firmware and Home Assistant)

Device firmware (ESPHome YAML), its sops-encrypted secrets and Home Assistant config live in `~/home-automation`
([mark-brannan/home-automation](https://github.com/mark-brannan/home-automation)), not here. A project's `esphome/` folder
here is a bench copy at most. For the desk presence sensor: `esphome/desk-presence-esp8266.yaml`, radar block
`esphome/common/ld2410.yaml`, tuning without a reflash in `docs/desk-presence-bringup.md`. Look there before asking
the user where firmware or secrets are.
