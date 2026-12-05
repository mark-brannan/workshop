"""Both brush-rail concepts in one 3D view, B set 40 along X beside A, and the overlap of each pair."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import trimesh
from shop.viewer import scad_body, write_viewer

HERE = Path(__file__).parent
S = HERE / "concept.scad"
specs = [("A mount", 'which="A"', 'body="mount"', "#b9a8e0"), ("A brush cartridge", 'which="A"', 'body="brush"', "#7ec8a0"),
         ("B mount", 'which="B"', 'body="mount"', "#b9a8e0"), ("B brush cartridge", 'which="B"', 'body="brush"', "#7ec8a0")]
with ThreadPoolExecutor(4) as pool:
    bodies = list(pool.map(lambda s: scad_body(s[0], S, [s[1], s[2]], s[3]), specs))
for b in bodies:
    print(b.name, "watertight", b.mesh.is_watertight, "vol", round(b.mesh.volume), "z", b.mesh.bounds[:, 2].round(2).tolist())
    if b.name.startswith("B"):
        b.mesh.apply_translation([45, 0, 0])
out = HERE / "out" / "brush-rail-concepts_3d.html"
out.parent.mkdir(exist_ok=True)
print(write_viewer(out, "brush rail: A grows down (left), B end rails (right)", bodies,
                   note="as installed · X along the lip, Y to the chute, Z up · B set 45 along X",
                   views={"A": ((8, -15, -12), (-40, -70, 10)), "B": ((53, -15, -12), (5, -70, 10))}, start="A"))
