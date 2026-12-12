# Fusion 360 scripts

Personal Fusion 360 automation, run from Fusion's own Scripts and Add-Ins
panel (Shift+S, Scripts, `+`, pick the script's folder, Run). Fusion wants
a folder holding `<name>.py` and `<name>.manifest` with matching names;
it will not load a bare `.py`. Not shell CLI tools: `adsk` is Fusion's
in-process API, unavailable outside it. Fusion runs on Windows or macOS,
so from WSL point it at the `\\wsl.localhost\<distro>\home\...` path;
`shop fusion` prints it.

- `merge_stl/` imports STL(s), converts mesh to BRep, boolean-combines,
  optionally sketches a circle and extrudes it on a datum plane or a
  geometrically selected face (largest planar / top / bottom /
  normal-match), and exports STEP+STL. Edit the `CONFIG` block at the top
  per job; it refuses to touch the design until the paths in it exist.
  Never yet run against a live Fusion: the first run is the validation.
- `export_all/` walks every project, folder and design in the active
  hub and writes each design's latest version as `.f3d` and `.step`
  under `C:\Users\<you>\fusion-export\<hub>\<project>\<folders>\`, with
  `manifest.csv` (one row per design: version, date, result) and
  `export.log`. Re-runs skip what is already there, so it resumes after
  a cancel and later fetches only new versions. `PROJECTS`, `FORMATS`
  and `ALL_VERSIONS` at the top narrow or widen it. Agents read the
  result from WSL at `/mnt/c/Users/<you>/fusion-export`.
