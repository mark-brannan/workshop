"""The dry box in place round the holder on its beam: one spool, and two, a tab each. Every stand-in is pencil (README).

Run: uv run python projects/spool-dry-box/assembly.py
"""

from pathlib import Path

from shop.viewer import STANDIN, Body, Scene, scad_body, write_viewer

HERE = Path(__file__).parent
SCAD = HERE / "model.scad"
PANELS = {"wall": "wall, on the beam", "door": "door, lifts off", "bottom": "bottom", "top": "top, tube exit",
          "left": "side, back", "right": "side, front"}
STANDINS = {"beam": ("beam (stand-in, guessed)", "#8a6d4b"), "holder": ("spool holder (stand-in)", "#55595e"),
            "spools": ("spool (stand-in)", "#c44d3a"), "screws": ("screws and spacers (bought)", STANDIN),
            "desiccant": ("room for the desiccant", "#e0b37a")}
CLEAR = "#8fc7e8"
VIEWS = {"three-quarter": ((60, -110, -30), (560, 330, 230)), "from the door": ((60, -110, -30), (760, -110, -30)),
         "from the front": ((60, -110, -30), (60, 640, -30))}


def bodies(spools: int) -> list[Body]:
    def one(part, name, color):
        return scad_body(name, SCAD, ['mode="3d"', f'part="{part}"', f"spools={spools}"], color)
    return [one(p, n, c) for p, (n, c) in STANDINS.items()] + [one(p, n, CLEAR) for p, n in PANELS.items()]


def render_png(scenes: list[Scene], out: Path) -> None:
    import pyvista as pv

    pv.OFF_SCREEN = True
    pl = pv.Plotter(off_screen=True, shape=(1, len(scenes)), window_size=(1800, 950))
    for i, s in enumerate(scenes):
        pl.subplot(0, i)
        pl.set_background("#1d1f21")
        for b in s.bodies:
            clear = b.color == CLEAR
            mesh = pv.wrap(b.mesh)
            pl.add_mesh(mesh, color=b.color, opacity=0.18 if clear else 1.0)
            pl.add_mesh(mesh.extract_feature_edges(30), color="#d8eefa" if clear else "#222222", line_width=2)
        target, camera = VIEWS["three-quarter"]
        pl.camera_position = [camera, target, (0, 0, 1)]
        pl.camera.zoom(0.95)
        pl.add_text(s.name, font_size=14, color="white")
    pl.screenshot(str(out))


def main() -> None:
    note = "draft: the beam, the holder's body and the room round them are guesses"
    scenes = [Scene("one spool, on the holder you have", bodies(1), VIEWS, note, "three-quarter"),
              Scene("two spools, needs a longer spindle", bodies(2), VIEWS, note, "three-quarter")]
    print(write_viewer(HERE / "out" / "spool-dry-box_3d.html", "spool dry box, draft", scenes=scenes))
    render_png(scenes, HERE / "out" / "one-or-two-spools.png")


if __name__ == "__main__":
    main()
