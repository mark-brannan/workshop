# Agent decisions

Append-only. Each entry is a call an agent made in pencil: a default it took
under the one-way-door test, with its undo. Written by `agent-decision`; the
heading is the UTC stamp, so `agent_decisions.md#<stamp>` links one entry.

### 20261112t233450z
- LM393 hole centre 7 mm from the header end, from the photo Undo: change ldr_hole_in after calipering ([#2](https://github.com/mark-brannan/workshop/pull/2))

### 20261112t233456z
- light sensor held by one screw plus a rest Undo: add a lip on the rest ([#2](https://github.com/mark-brannan/workshop/pull/2))

### 20261117t233234z
- Piezo N-FET source wired to J201 pin 16 (GND) Undo: change the source row to J201 pin 12 or 14 ([#3](https://github.com/mark-brannan/workshop/pull/3))

### 20261120t093844z
- masthead-sky-sensor UV: AS7331 over hand-fitting LTR-390's last stock Undo: swap the UV row back before any board order ([#5](https://github.com/mark-brannan/workshop/pull/5))

### 20261129t134657z
- Measurements and fits drafted as its own AGENTS.md section, after Fit numbers, not folded into Conventions ([#10](https://github.com/mark-brannan/workshop/pull/10))

### 20261203t005311z
- fin numbers table lives in RUNBOOK.md, not AGENTS.md table carries the tool's 1.0 thickness and 0.2/0.3 gap, not the first draft's 0.5-1.0 and ~0.5 'ribs' read as the touch points between fin and part Undo: move the section, or edit the table rows ([#12](https://github.com/mark-brannan/workshop/pull/12))

### 20261203t012608z
- A fin stands on a foot, a brim, or the part below it (was: a foot or a brim), on a review nit Undo: revert 59fd4bb ([#12](https://github.com/mark-brannan/workshop/pull/12#discussion_r4778593050)) ([#12](https://github.com/mark-brannan/workshop/pull/12))

### 20261203t012613z
- The 45° tilt stays named at rung 2; review nit to move it declined Undo: move the tilt sentence to rung 3 in AGENTS.md ([#12](https://github.com/mark-brannan/workshop/pull/12#discussion_r4778592787)) ([#12](https://github.com/mark-brannan/workshop/pull/12))

### 20261203t032036z
- install-support-fins prints how to get Node 20.10+ rather than installing Node itself (system-wide, needs sudo) Undo: fetch a Node tarball into ~/.local/opt instead ([#14](https://github.com/mark-brannan/workshop/pull/14))

### 20261203t032041z
- support-fins pinned to v1.0.14, the latest release, by the release asset's sha256 Undo: change VERSION/SHA256 in the script ([#14](https://github.com/mark-brannan/workshop/pull/14))

### 20261204t054109z
- The read of a best-practices entry is binding, its content is not An entry is added when a real part needs it, never filled from recall ahead of need Borrowed knowledge is pencil and moves to pen as a measurement does The dovetail bevel-direction line is marked pen, as geometry and not a fit Undo: edit or drop the line in the PR before merge ([#16](https://github.com/mark-brannan/workshop/pull/16))

### 20261204t055624z
- dependabot covers github-actions only, not uv deps Undo: add a uv entry to .github/dependabot.yml ([#17](https://github.com/mark-brannan/workshop/pull/17))

### 20261204t110330z
- The PETG-or-ASA mismatch has no matching entry, so it sits in its own closing section, Mismatches without an entry Undo: move or edit the line ([#21](https://github.com/mark-brannan/workshop/pull/21))

### 20261204t110335z
- Borrowed rows (trade practice) are written from recall, one to three per entry, for the reviewer to check Undo: move or edit the line ([#21](https://github.com/mark-brannan/workshop/pull/21))

### 20261204t110339z
- The 45-degree tilt mismatch sits under Breakaway supports, beside the fins it was said about Undo: move or edit the line ([#21](https://github.com/mark-brannan/workshop/pull/21))

### 20261209t100848z
- slivers GAP 0.15 not 0.3: 0.3 fired on drawn 0.2 print clearances slivers EDGE 0.06: the mount's lip-root edges are 0.0500 slivers print a place only where two checks agree: alone they gave 671 lines over 89 STLs slivers thin pieces kept only 0.8 to 3 mm long: shorter is a corner, longer runs along a drawn edge slivers slice at vertex-level midpoints, at most 60 per axis ([#26](https://github.com/mark-brannan/workshop/pull/26))

### 20261210t062940z
- shop watch keeps watching for a fault 10 min after a job ends (brief's default; observed gap 5.5 min) Undo: change AFTER_MIN ([#30](https://github.com/mark-brannan/workshop/pull/30))

### 20261210t063002z
- shop watch checkpoint frames at least every 5% of the job's estimated time, under the 15 min ceiling (brief's default) Undo: change FRAME_SHARE ([#30](https://github.com/mark-brannan/workshop/pull/30))

### 20261210t063019z
- a watched job's end goes to its own Watched jobs section of print-status.md, newest 10 kept, not into a project's row: a gcode name maps to no one project and rows hold the user's words Undo: write into project rows instead ([#30](https://github.com/mark-brannan/workshop/pull/30))

### 20261210t063035z
- shop watch names filament used under 97% of the slicer's plan as never laid down Undo: change DROPPED_SHARE ([#30](https://github.com/mark-brannan/workshop/pull/30))

### 20261210t063044z
- part hidden comes from the judge's HIDDEN reply, not toolhead geometry: checkpoint frames are timelapse frames taken before the position Klipper reports Undo: drop HIDDEN from JUDGE ([#30](https://github.com/mark-brannan/workshop/pull/30))

### 20261210t063053z
- a fault within the post-job watch exits 1, a fault for the user; 10 unanswered polls in the window count as one Undo: return 3 after any end ([#30](https://github.com/mark-brannan/workshop/pull/30))

### 20261210t063345z
- shop.debris NOTCH=1.5, RISER=0.1, clash face >= STEP wide, strip facets within x2 width; 'fires on every item' read as every family; case 2 (bare-print holder end plate) argued real, same cut as the 1d4f60f holder lumps ([#31](https://github.com/mark-brannan/workshop/pull/31))

### 20261210t134008z
- Allowed ssh probes to the K2 are an exact list of read-only commands, not a wildcard; kill and restart denied by first word Undo: revert ([#35](https://github.com/mark-brannan/workshop/pull/35))

### 20261220t053954z
- extra frames follow the tip ratio alone, so a fully brimmed part over 2.5 gets them too a kept 3MF more than 0.25 mm off the job's height is treated as rebuilt since the slice and not used breakaway fins and props are judged like any other object on the bed old print log entries stay as they are; only the a4cf20d entry gets a Footing line Undo: revert PR 40 ([#40](https://github.com/mark-brannan/workshop/pull/40))

### 20261220t054011z
- two plates count as the same solid when surfaces agree within 0.005 mm Undo: change the SAME constant in src/shop/plate.py ([#41](https://github.com/mark-brannan/workshop/pull/41))

### 20261220t054017z
- a plate without slicer settings is also left alone when its solid is the same Undo: revert the PR ([#41](https://github.com/mark-brannan/workshop/pull/41))

### 20261220t055245z
- a 3MF shape committed within an hour of the slice is taken as the sliced one; later, the watch says so and the frames still follow the 3MF preflight's stale g-code check still skips plates/out Undo: revert PR 40 ([#40](https://github.com/mark-brannan/workshop/pull/40))

### 20261220t055355z
- a plate's old STL stays on disk when the solid is the same, so small changes cannot add up unseen Undo: write the fresh STL in build()'s unchanged path ([#41](https://github.com/mark-brannan/workshop/pull/41))

### 20261220t060435z
- replaces the earlier line that preflight skips plates: its stale g-code check now covers plates/out, with a one hour allowance for plates only Undo: revert PR 40 ([#40](https://github.com/mark-brannan/workshop/pull/40))

### 20261220t061248z
- A push to main is narrowed to the changed projects, like a pull request, and is never cancelled by a later push. Undo: change the push case in build.yml to --all ([#43](https://github.com/mark-brannan/workshop/pull/43))

### 20261220t061253z
- CI pins BOSL2 to one commit; the install script still follows its tip on a box. Undo: drop BOSL2_COMMIT from build.yml ([#43](https://github.com/mark-brannan/workshop/pull/43))

### 20261220t061257z
- The build times out at 5 minutes per push and 20 for every project; the 20 rests on an estimate. Undo: change timeout-minutes in build.yml ([#43](https://github.com/mark-brannan/workshop/pull/43))

### 20261220t062432z
- Alarm box concepts A and B share one board compartment, so they differ only in where the buzzer sits. Undo: draw the compartments apart in concepts.py ([#44](https://github.com/mark-brannan/workshop/pull/44))

### 20261220t062533z
- A change to shared code tests six OpenSCAD projects (esp32-freenove-mount, imu-tray, k2-chain-cover, k2-clip-in-filament-buffer-side-mount, k2-plus-y, rudder-sensor-pedestal) plus every project with no OpenSCAD in it. Undo: change REPRESENTATIVE in scripts/ci_projects.py ([#43](https://github.com/mark-brannan/workshop/pull/43))

### 20261220t085237z
- the changed-shape note gets 10 s in all, ssh and git together a plate committed within 10 minutes of its slice counts as the sliced one, down from an hour Undo: revert PR 46 ([#46](https://github.com/mark-brannan/workshop/pull/46))

### 20261220t090411z
- the changed-shape note runs at a job's first frame only, so a footing that reads late gets its frames but no note Undo: revert PR 46 ([#46](https://github.com/mark-brannan/workshop/pull/46))

### 20261220t120850z
- shared slicer profiles are JSON text in profiles/, not 3MFs asa-cf keeps the heater-fan box's strength settings whole Undo: revert the PR, or edit profiles/*.json ([#48](https://github.com/mark-brannan/workshop/pull/48))

### 20261220t124650z
- shop slice refuses a slice whose part fan cannot be read from the g-code, not only one over the cap Undo: revert the PR ([#50](https://github.com/mark-brannan/workshop/pull/50))

### 20261227t215534z
- K2 rung patches not yet applied live in projects/k2-plus-mods/ladder/, outside apply.sh's reach Undo: move the file into patches/ ([#56](https://github.com/mark-brannan/workshop/pull/56))

### 20261227t215557z
- SCREWS_TILT_CALCULATE macro refuses during a job, homes when needed and passes its parameters on, unlike upstream's K2 Plus one Undo: use upstream's four-line macro ([#56](https://github.com/mark-brannan/workshop/pull/56))

### 20261227t220448z
- HALMET D2 and D3 share one shielded pair, the drain wire as their ground Undo: Belden 9493 through a PG9 gland, hole drilled to 16 ([#58](https://github.com/mark-brannan/workshop/pull/58))

### 20261227t220459z
- The HALMET external wire table sits in workshop's project README, since the cable's diameter picks the gland; the plan is linked at its last public commit Undo: move the table to symphony and link it ([#58](https://github.com/mark-brannan/workshop/pull/58))

### 20261227t222935z
- the friction formula sits in shop.formulas.hinge, not travel.py the README's claim that the lid closes from every angle is corrected in place Undo: move friction_circle to travel.py; restore the README sentence ([#59](https://github.com/mark-brannan/workshop/pull/59))

### 20261227t224945z
- shop floating counts plastic within 0.3 mm straight below as holding a piece, so breakaway fins are not false alarms shop build and shop slice warn on a floating island and never refuse; only the shop floating command exits 1 Undo: GAP in src/shop/floating.py ([#60](https://github.com/mark-brannan/workshop/pull/60))

### 20261227t231154z
- tool-caddy: 14 thin drivers, bores at the driver's diameter plus 0.5, open at the top, drivers drawn narrowed at the clips Undo: f_n and f_bore_play in projects/tool-caddy/model.scad ([#61](https://github.com/mark-brannan/workshop/pull/61))

### 20261227t231336z
- chain cover fins: one-layer gap with ribs, six fins not eight, sliced in ASA, own plate file Undo: set the drop in fin() larger; layer_h=0.24 and shop slice asa-cf; add rows to fins; delete the plate ([#62](https://github.com/mark-brannan/workshop/pull/62))

### 20261227t232434z
- chamber-wait logger only reads Moonraker; cold is chamber at or below 30 C, pinned is full bed power 60 s, wait done at 48 C ([#63](https://github.com/mark-brannan/workshop/pull/63))

### 20261227t232442z
- Alarm trigger fallback: the 2N3904 replaces the XY-MOS module, not drives it, since driving it would invert the signal; R1 and R2 both 1 kOhm Bench check runs at 3.3 V and at 2.5 V; the README had 2.5 V only Undo: change R1/R2 in bench-check.drawio and bench-check.md (no PR, branch main)

### 20261227t233645z
- The piezo cable's second wire stays unused; the trigger returns through the HALMET's own 12 V feed Undo: land the second wire on both grounds ([#58](https://github.com/mark-brannan/workshop/pull/58))

### 20261227t234119z
- halmet-alarm-box is drawn as concept B, sound out the bottom, inferring the buzzer's sound holes are on its side Undo: holes in the face: concept A of workshop#44, which shares the board compartment ([#65](https://github.com/mark-brannan/workshop/pull/65))

### 20261227t234130z
- the louder alarm box is its own project, halmet-alarm-box, in build123d, with a three-piece fit gauge; halmet-piezo-pod stays Undo: delete projects/halmet-alarm-box and its link ([#65](https://github.com/mark-brannan/workshop/pull/65))

### 20261228t000930z
- nozzle camera poses compared with the slicer's tree supports as a yardstick, and the drawing script kept beside side_view.py Undo: delete pose_views.py; redraw with another support type ([#67](https://github.com/mark-brannan/workshop/pull/67))

### 20261229t013535z
- TCA9509 replaces PCA9306 on the masthead board, with the VEML7700 behind it too 6-way 3.5 mm pluggable screw terminal for the mast cable HT7533-1 makes 3.3 V from the cable's 12 V 2.2k cable pull-ups at the mast end 100 ppm/K resistor for the AS7331 reference schematic generated by model.py Undo: revert the PR, or change the part in model.py, before a board is ordered ([#68](https://github.com/mark-brannan/workshop/pull/68))

### 20261229t015301z
- Is home-automation the one home for the desk sensor config? Yes Undo: git revert of the revert commit (no PR, branch main)

### 20261229t020606z
- spool-dry-box: 'wall size' read as acrylic thickness; box hangs on its own four screws, lift-off door, desiccant loose under the spool Undo: revert or redraw the wall; the sizes are inputs in model.scad ([#70](https://github.com/mark-brannan/workshop/pull/70))

### 20261230t050509z
- New project folder k2-toolhead-tube-arc for the study, linked from small-mods.md Drawing code kept so the picture can be redrawn once the lid gap is measured Undo: revert the PR ([#72](https://github.com/mark-brannan/workshop/pull/72))

### 20261230t050542z
- tuning jobs written as g-code by script, not sliced in OrcaSlicer shaper job measures only, never saves pressure advance before flow; advance 0.010-0.070, flow 0.89-1.01 Undo: listed under Pencil in the PR body ([#73](https://github.com/mark-brannan/workshop/pull/73))

### 20261230t054407z
- shop pull is its own command and module; a heat-set insert is given as 0.26 to 1.0 of a published relation, the low end being the least share in the maker's tests; torque is left out and named Undo: drop insert_pull_out and --insert; rename the command ([#74](https://github.com/mark-brannan/workshop/pull/74))

### 20261230t054622z
- k2 rung 4: our own mesh macro, keyed on the bed target and the chamber heater's own target, with Z homed again after a soak Undo: reverse the choice in ladder/rung4-bed-meshes.patch, as listed under Pencil in the PR ([#75](https://github.com/mark-brannan/workshop/pull/75))

### 20261230t070500z
- rung 5's restart script also runs by hand, not only after SAVE_CONFIG written in Python, not upstream's shell script that needs curl no emergency stop when recovery fails; it says NOT READY and stops 120 s for a start where upstream has 60 upstream's backup pruning and CXSAVE_CONFIG skip left out patch sits in ladder/, not patches/ as the card says Undo: see the PR body's Pencil list, one undo each ([#76](https://github.com/mark-brannan/workshop/pull/76))

### 20261230t084309z
- k2 rung 6: our two soak macros added to upstream's fast-stop list Undo: drop CHAMBER_SOAK and _CHAMBER_SOAK_STEP from the module's list ([#78](https://github.com/mark-brannan/workshop/pull/78))

### 20261230t084315z
- k2 rung 6: safe-XY guard included though it would not have stopped the 22 Nov gouge Undo: delete [k2_prtouch_safe_xy] from start_guards.cfg ([#78](https://github.com/mark-brannan/workshop/pull/78))

### 20261230t084320z
- k2 rung 6: one cfg file for both modules Undo: split start_guards.cfg in two ([#78](https://github.com/mark-brannan/workshop/pull/78))

### 20261230t084325z
- k2 rung 6: heat hold after a cancelled job left as it is Undo: skip _HEAT_HOLD_SAVE on a cancel ([#78](https://github.com/mark-brannan/workshop/pull/78))

### 20261231t091536z
- `coverage` added to the project dependencies (and `uv.lock`), run as `coverage run -m pytest`, sysmon tracer to keep the 5 minute job's time down. ([#81](https://github.com/mark-brannan/workshop/pull/81))

### 20261231t091541z
- Every Python file in the repo counts, run or not, so the total's denominator does not shift with the picked projects. ([#81](https://github.com/mark-brannan/workshop/pull/81))
